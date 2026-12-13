import os
from datetime import datetime,timezone
from pathlib import Path
import tempfile
import unittest

from cryptography.fernet import Fernet
from jsonschema import Draft202012Validator,FormatChecker,ValidationError

from learner_memory import EncryptedMemoryStore,MemoryConflict,generate_key
from brain import decide


class EncryptedMemoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.repo=self.root/"repo"
        self.repo.mkdir()
        self.path=self.root/"private"/"learner-memory.enc"
        self.key=generate_key()
        self.now=datetime(2026,12,13,12,0,tzinfo=timezone.utc)
        self.store=EncryptedMemoryStore(self.path,self.key,repo_root=self.repo,
                                        clock=lambda:self.now)

    def tearDown(self):
        self.temp.cleanup()

    def payload(self,**changes):
        value=dict(
            complete=True,
            errors=[dict(topic="Flexion",assignment_id="assignment-opaque-1",
                         confirmed=True,independent=True,status="error")],
            records=[dict(id="record-opaque-1",kind="vocabulary",module="V04",
                          reviewed=True,due="2026-12-14",state="aktiv",stage=1,
                          prior_learning=True,delayed_transfer_verified=False,
                          streak=1,lapses=0)],
            attempts=[],
            skill_evidence={"grammar":{"reviewed":True,"recurring_errors":1}},
            grammar_evidence={"G02":{"reviewed":True,"recurring_errors":1}},
            vocabulary_evidence={"V04":{"reviewed":True,"overdue":1}})
        value.update(changes)
        return value

    def test_encrypted_round_trip_and_revision(self):
        saved=self.store.save(self.payload(),expected_revision=0)
        self.assertEqual(saved["revision"],1)
        self.assertEqual(self.store.load(),saved)
        self.assertTrue(self.path.is_file())
        if os.name!="nt":
            import stat
            self.assertEqual(stat.S_IMODE(self.path.stat().st_mode),0o600)
            self.assertEqual(stat.S_IMODE(self.path.parent.stat().st_mode),0o700)
        raw=self.path.read_bytes()
        self.assertTrue(raw.startswith(b"DEUTSCH-PRIVATE-MEMORY-V1\\n"))
        self.assertNotIn(b"assignment-opaque-1",raw)
        self.assertNotIn(b'"records"',raw)
        with self.assertRaises(MemoryConflict):
            self.store.save(self.payload(),expected_revision=0)
        self.now=datetime(2026,12,14,12,0,tzinfo=timezone.utc)
        updated=self.store.save(self.payload(complete=False),expected_revision=1)
        self.assertEqual(updated["revision"],2)
        self.assertEqual(updated["snapshot_id"],saved["snapshot_id"])
        self.assertEqual(updated["created_at"],saved["created_at"])
        self.assertFalse(updated["complete"])

    def test_unknown_or_raw_submission_fields_are_rejected(self):
        with self.assertRaises(ValueError):
            self.store.save(self.payload(submission="full learner answer"),expected_revision=0)
        with self.assertRaises(ValueError):
            self.store.save(self.payload(records=[dict(id="x",kind="vocabulary",
                module="V04",reviewed=True,due="2026-12-14",email="private@example.test")]),
                expected_revision=0)

    def test_wrong_key_and_tampering_fail_closed(self):
        self.store.save(self.payload(),expected_revision=0)
        wrong=EncryptedMemoryStore(self.path,Fernet.generate_key(),repo_root=self.repo)
        with self.assertRaises(ValueError):
            wrong.load()
        raw=bytearray(self.path.read_bytes())
        raw[-1]^=1
        self.path.write_bytes(raw)
        with self.assertRaises(ValueError):
            self.store.load()

    def test_encrypted_backup_and_restore(self):
        saved=self.store.save(self.payload(),expected_revision=0)
        backup=self.store.export_encrypted(self.root/"private"/"backup.enc")
        restored_store=EncryptedMemoryStore(self.root/"restore"/"memory.enc",self.key,
                                            repo_root=self.repo,clock=lambda:self.now)
        restored=restored_store.restore_encrypted(backup)
        self.assertEqual(restored,saved)
        self.assertEqual(restored_store.load(),saved)
        with self.assertRaises(FileExistsError):
            self.store.export_encrypted(backup)

    def test_delete_is_logical_and_idempotent(self):
        self.store.save(self.payload(),expected_revision=0)
        self.assertTrue(self.store.delete())
        self.assertFalse(self.store.delete())
        with self.assertRaises(FileNotFoundError):
            self.store.load()

    def test_store_must_be_outside_repository(self):
        with self.assertRaises(ValueError):
            EncryptedMemoryStore(self.repo/"learner-records.enc",self.key,repo_root=self.repo)

    def test_symlink_store_paths_are_rejected(self):
        link=self.root/"broken-link.enc"
        try:
            link.symlink_to(self.root/"missing-target.enc")
        except (OSError,NotImplementedError):
            self.skipTest("symlink creation is not available on this runner")
        with self.assertRaises(ValueError):
            EncryptedMemoryStore(link,self.key,repo_root=self.repo)

    def test_brain_uses_loaded_snapshot_without_treating_missing_as_empty(self):
        saved=self.store.save(self.payload(),expected_revision=0)
        loaded=self.store.load()
        request=dict(intent="study",minutes=45,today="2026-12-17",
                     window_start="2026-12-10",session_id="synthetic-memory-test")
        self.assertEqual(decide(request)["action"],"load_snapshot")
        self.assertEqual(decide(request,loaded)["action"],"advisory_plan")
        incomplete=dict(loaded,complete=False)
        self.assertEqual(decide(request,incomplete)["action"],"load_snapshot")

    def test_snapshot_schema_is_valid_and_strict(self):
        schema_path=Path(__file__).resolve().parents[1]/"knowledge/retention/snapshot.schema.json"
        import json
        schema=json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        saved=self.store.save(self.payload(),expected_revision=0)
        validator.validate(saved)
        with self.assertRaises(ValidationError):
            validator.validate(dict(saved,submission="raw learner text"))

    def test_missing_file_and_invalid_revision(self):
        with self.assertRaises(FileNotFoundError):
            self.store.load()
        for revision in (True,-1,1.0):
            with self.assertRaises(ValueError):
                self.store.save(self.payload(),expected_revision=revision)


if __name__=="__main__":
    unittest.main()
