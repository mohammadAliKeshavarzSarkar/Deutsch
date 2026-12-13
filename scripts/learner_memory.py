"""Encrypted local learner-evidence snapshots with explicit lifecycle controls.

The key is caller-managed and is never written beside the encrypted data.
This adapter is single-writer, local-file storage; it is not a cloud sync service.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import stat
import tempfile
import uuid

from cryptography.fernet import Fernet, InvalidToken
from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).resolve().parents[1]
SCHEMA_PATH=ROOT/"knowledge/retention/snapshot.schema.json"
MAGIC=b"DEUTSCH-PRIVATE-MEMORY-V1\\n"
MAX_PLAINTEXT_BYTES=4*1024*1024
MAX_ENCRYPTED_BYTES=6*1024*1024
PAYLOAD_REQUIRED={"complete","errors","records","attempts"}
PAYLOAD_OPTIONAL={"skill_evidence","grammar_evidence","vocabulary_evidence"}
PAYLOAD_FIELDS=PAYLOAD_REQUIRED|PAYLOAD_OPTIONAL

with SCHEMA_PATH.open("r",encoding="utf-8") as stream:
    _SCHEMA=json.load(stream)
Draft202012Validator.check_schema(_SCHEMA)
_VALIDATOR=Draft202012Validator(_SCHEMA,format_checker=FormatChecker())


class MemoryConflict(RuntimeError):
    """The caller's expected revision is stale; reload before writing."""


def generate_key():
    """Generate a Fernet key. Store it in an OS credential vault, not in Git."""
    return Fernet.generate_key()


def _safe_external_path(path,repo_root):
    raw=Path(path).expanduser()
    absolute=Path(os.path.abspath(str(raw)))
    for candidate in (absolute,*absolute.parents):
        if candidate.is_symlink():
            raise ValueError("symlink paths are not allowed for private memory")
    resolved=absolute.resolve(strict=False)
    root=Path(repo_root).resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        pass
    else:
        raise ValueError("private memory must be stored outside the repository")
    if resolved==root:
        raise ValueError("invalid private memory path")
    if resolved.exists() and not resolved.is_file():
        raise ValueError("memory path must be a file")
    return resolved


def _validate_snapshot(snapshot):
    errors=sorted(_VALIDATOR.iter_errors(snapshot),
                  key=lambda e:(list(map(str,e.absolute_path)),e.message))
    if errors:
        first=errors[0]
        location="/".join(str(x) for x in first.absolute_path) or "<root>"
        raise ValueError("invalid learner snapshot at "+location+": "+first.message)
    created=datetime.fromisoformat(snapshot["created_at"].replace("Z","+00:00"))
    updated=datetime.fromisoformat(snapshot["updated_at"].replace("Z","+00:00"))
    if created.tzinfo is None or updated.tzinfo is None or updated<created:
        raise ValueError("invalid snapshot chronology")
    return snapshot


class EncryptedMemoryStore:
    """One encrypted snapshot per file; callers supply and protect the key.

    Use a dedicated directory with private OS permissions. On Windows, ensure
    the directory inherits a restrictive user-only ACL. This class does not
    create or persist keys and does not provide multi-process locking.
    """
    def __init__(self,path,key,*,repo_root=None,clock=None):
        self.repo_root=Path(repo_root or ROOT).resolve()
        self.path=_safe_external_path(path,self.repo_root)
        self._fernet=Fernet(key)
        self._clock=clock or (lambda:datetime.now(timezone.utc))

    @staticmethod
    def generate_key():
        return generate_key()

    def _check_current_path(self):
        for candidate in (self.path,*self.path.parents):
            if candidate.is_symlink():
                raise ValueError("memory path became a symlink")
        if self.path.exists() and not self.path.is_file():
            raise ValueError("memory path must be a file")

    def _decode(self,raw):
        if not isinstance(raw,bytes) or len(raw)>MAX_ENCRYPTED_BYTES or not raw.startswith(MAGIC):
            raise ValueError("invalid encrypted memory envelope")
        try:
            plaintext=self._fernet.decrypt(raw[len(MAGIC):])
        except InvalidToken as exc:
            raise ValueError("memory authentication failed; check the key or backup integrity") from exc
        if len(plaintext)>MAX_PLAINTEXT_BYTES:
            raise ValueError("learner snapshot exceeds size limit")
        try:
            snapshot=json.loads(plaintext.decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError) as exc:
            raise ValueError("invalid encrypted snapshot payload") from exc
        if not isinstance(snapshot,dict):
            raise ValueError("snapshot object required")
        return _validate_snapshot(snapshot)

    @staticmethod
    def _atomic_write(path,raw):
        parent=path.parent
        parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        if os.name!="nt":
            permissions=stat.S_IMODE(parent.stat().st_mode)
            if permissions & 0o077:
                raise PermissionError("memory directory must be owner-only (chmod 700)")
        fd,temp_name=tempfile.mkstemp(prefix="."+path.name+".",suffix=".tmp",dir=parent)
        temp=Path(temp_name)
        try:
            if os.name!="nt":
                os.fchmod(fd,0o600)
            with os.fdopen(fd,"wb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp,path)
            if os.name!="nt":
                os.chmod(path,0o600)
        finally:
            if temp.exists():
                temp.unlink()

    def load(self):
        self._check_current_path()
        if self.path.stat().st_size>MAX_ENCRYPTED_BYTES:
            raise ValueError("encrypted learner snapshot exceeds size limit")
        raw=self.path.read_bytes()
        return self._decode(raw)

    def save(self,payload,*,expected_revision):
        """Replace the complete snapshot only when its revision still matches.

        First save uses expected_revision=0. Subsequent saves must use the
        revision returned by load() or the preceding save().
        """
        if not isinstance(payload,dict) or set(payload)-PAYLOAD_FIELDS or PAYLOAD_REQUIRED-set(payload):
            raise ValueError("snapshot payload fields")
        if type(expected_revision) is not int or expected_revision<0:
            raise ValueError("expected revision")
        self._check_current_path()
        current=self.load() if self.path.exists() else None
        current_revision=current["revision"] if current else 0
        if expected_revision!=current_revision:
            raise MemoryConflict("stale snapshot revision")
        now=self._clock()
        if not isinstance(now,datetime) or now.tzinfo is None:
            raise ValueError("clock must return a timezone-aware datetime")
        now_text=now.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
        snapshot={
            "schema_version":1,
            "snapshot_id":current["snapshot_id"] if current else str(uuid.uuid4()),
            "revision":current_revision+1,
            "created_at":current["created_at"] if current else now_text,
            "updated_at":now_text,
            "complete":payload["complete"],
            "errors":payload["errors"],
            "records":payload["records"],
            "attempts":payload["attempts"],
            "skill_evidence":payload.get("skill_evidence",{}),
            "grammar_evidence":payload.get("grammar_evidence",{}),
            "vocabulary_evidence":payload.get("vocabulary_evidence",{})
        }
        _validate_snapshot(snapshot)
        plaintext=json.dumps(snapshot,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")
        if len(plaintext)>MAX_PLAINTEXT_BYTES:
            raise ValueError("learner snapshot exceeds size limit")
        encrypted=MAGIC+self._fernet.encrypt(plaintext)
        self._atomic_write(self.path,encrypted)
        return snapshot

    def export_encrypted(self,destination):
        """Create a ciphertext-only backup. Existing destinations are never overwritten."""
        self.load()  # Authenticate and validate before exporting.
        target=_safe_external_path(destination,self.repo_root)
        if target==self.path:
            raise ValueError("backup destination must differ from the live store")
        if target.exists():
            raise FileExistsError(target)
        self._atomic_write(target,self.path.read_bytes())
        return target

    def restore_encrypted(self,source):
        """Restore a verified ciphertext backup into an empty store using the same key."""
        self._check_current_path()
        if self.path.exists():
            raise FileExistsError("restore requires an empty destination store")
        backup=_safe_external_path(source,self.repo_root)
        if not backup.is_file():
            raise FileNotFoundError(backup)
        if backup.stat().st_size>MAX_ENCRYPTED_BYTES:
            raise ValueError("encrypted learner backup exceeds size limit")
        raw=backup.read_bytes()
        snapshot=self._decode(raw)
        self._atomic_write(self.path,raw)
        return snapshot

    def delete(self):
        """Logically delete the live ciphertext; backups and filesystem remnants may remain."""
        self._check_current_path()
        if not self.path.exists():
            return False
        self.path.unlink()
        return True
