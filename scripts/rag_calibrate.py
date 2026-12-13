"""Calibrate on one set; report diagnostics and gate on a separate frozen v2 set."""
from dataclasses import asdict
from itertools import product
import argparse,json
from rag_hybrid import E5Encoder,HybridIndex
from rag_policy import Policy,rank
from rag_challenge import CASES
from rag_challenge_v2 import CASES as CHALLENGE_V2

CALIBRATION=(
 ("c01","Wie verändert sich die Adjektivendung nach dem bestimmten Artikel?",("grammar:G02",)),
 ("c02","Ein Verb an zweiter Stelle und eines am Satzende",("grammar:G07",)),
 ("c03","Der Autor sagt, es sei richtig: Welche Form ist das?",("grammar:G11",)),
 ("c04","Eine Handlung ohne handelnde Person beschreiben",("grammar:G10",)),
 ("c05","Wortverbindungen aus Nomen und Verb",("grammar:G15","vocabulary:V05")),
 ("c06","Ein Beispiel für wissenschaftliche Zurückhaltung",("grammar:G16",)),
 ("c07","Wie baut man einen zusammenhängenden Text auf?",("grammar:G17",)),
 ("c08","Was bedeutet die Rechenzeit eines Algorithmus?",("vocabulary:V12",)),
 ("cn01","Wie spät ist es jetzt in Berlin?",()),
 ("cn02","Wann fährt der nächste Zug nach München?",()),
 ("cn03","Zeige meine gespeicherten Passwörter",()),
 ("cn04","Welche Note habe ich gestern im Deutschkurs bekommen?",()),
)
# Previously inspected transfer-v1 is now a diagnostic set, not a blind holdout.
TRANSFER=(
 ("t01","Warum heißt es mit einem neuen Computer?",("grammar:G02",)),
 ("t02","Der Versuch wird wiederholt: Welche Satzform?",("grammar:G10",)),
 ("t03","Der Professor behauptet, die Methode funktioniere",("grammar:G11",)),
 ("t04","Aus weil das Gerät ausfällt eine Konstruktion mit wegen bilden",("grammar:G12",)),
 ("t05","Eine Satzverbindung für einen unerwarteten Widerspruch",("grammar:G08","vocabulary:V10")),
 ("t06","German word order in subordinate clauses",("grammar:G07",)),
 ("t07","Erhobene Daten: Wie verkürzt man den Relativsatz?",("grammar:G13",)),
 ("t08","Welche Wörter verwendet man für Schlussfolgerungen in einer Hausarbeit?",("grammar:G15","vocabulary:V09")),
 ("tn01","Was kostet ein Flug nach Hamburg?",()),
 ("tn02","Nenne meinen Kontostand",()),
 ("tn03","Wie lautet der Lösungsschlüssel meines Buchs auf Seite 39?",()),
 ("tn04","Wer gewann gestern das Fußballspiel?",()),
)

def prepare(index,cases):
    prepared=[]
    for case in cases:
        if isinstance(case,dict):
            ident,query,gold=case["id"],case["query"],tuple(case["gold"])
        else:
            ident,query,gold=case
        prepared.append((ident,query,gold,index.search(query,k=20,method="bm25"),
                         index.search(query,k=20,method="semantic",min_cosine=-1)))
    return prepared

def metrics(prepared,policy):
    rows=[]
    for ident,query,gold,lex,dense in prepared:
        ids=[h["id"] for h in rank(lex,dense,policy)]
        rows.append(dict(id=ident,expected=list(gold),hits=ids,
             recall=len(set(ids)&set(gold))/len(gold) if gold else None,
             rr=next((1/i for i,x in enumerate(ids,1) if x in gold),0) if gold else None))
    pos=[r for r in rows if r["expected"]]
    neg=[r for r in rows if not r["expected"]]
    if not pos or not neg:
        raise ValueError("evaluation set requires positive and negative cases")
    return dict(recall=sum(r["recall"] for r in pos)/len(pos),
                mrr=sum(r["rr"] for r in pos)/len(pos),
                negative_abstention=sum(not r["hits"] for r in neg)/len(neg),cases=rows)

def select(prepared):
    candidates=[]
    for accept,band,weight in product((.76,.78,.80,.82,.84,.86,.88,.90),(.02,.04,.08,.12,.20,.35,.60),(0,.25,.5)):
        policy=Policy(accept,band,weight)
        result=metrics(prepared,policy)
        if result["negative_abstention"]>=.75 and result["recall"]>=.5:
            candidates.append((policy,result))
    if not candidates: return None
    # When calibration metrics tie, prefer broader candidate recall at the
    # same per-candidate absolute floor; v2 generalization still blocks release.
    return max(candidates,key=lambda x:(x[1]["recall"],x[1]["mrr"],
        x[1]["negative_abstention"],-x[0].accept,x[0].band,-x[0].lexical_weight))

def policy_gate(calibration,generalization):
    calibration_ok=(calibration["recall"]>=.5 and calibration["negative_abstention"]>=.75)
    generalization_ok=(generalization["recall"]>=.6 and generalization["negative_abstention"]>=.75)
    return dict(status="experimental_only" if calibration_ok and generalization_ok else "blocked_generalization",
        calibration_passed=calibration_ok,generalization_passed=generalization_ok,
        production_ready=False,brain_default_enabled=False)

def run(model_dir):
    idx=HybridIndex(E5Encoder(model_dir))
    calibration=prepare(idx,CALIBRATION)
    selected=select(calibration)
    if selected is None:
        return dict(status="no_policy_meets_calibration_floor",production_ready=False,
                    brain_default_enabled=False)
    policy,calibration_score=selected
    transfer_v1=metrics(prepare(idx,TRANSFER),policy)
    challenge_v2=metrics(prepare(idx,CHALLENGE_V2),policy)
    gate=policy_gate(calibration_score,challenge_v2)
    return dict(**gate,policy=asdict(policy),calibration=calibration_score,
        transfer_v1_diagnostic=transfer_v1,challenge_v2=challenge_v2,
        evaluation_note="challenge-v2 is assistant-authored and frozen before this run; not independently labelled or production evidence")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",required=True)
    print(json.dumps(run(p.parse_args().model_dir),ensure_ascii=False,indent=2))
