"""Small separate calibration set; challenge v1 stays unchanged."""
from dataclasses import asdict
from itertools import product
from time import perf_counter
import argparse,json
from rag_hybrid import E5Encoder,HybridIndex
from rag_policy import Policy,rank
from rag_challenge import CASES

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
    return [(ident,query,gold,index.search(query,k=20,method="bm25"),
             index.search(query,k=20,method="semantic",min_cosine=-1))
            for ident,query,gold in cases]

def metrics(prepared,policy):
    rows=[]
    for ident,query,gold,lex,dense in prepared:
        ids=[h["id"] for h in rank(lex,dense,policy)]
        rows.append(dict(id=ident,expected=list(gold),hits=ids,
             recall=len(set(ids)&set(gold))/len(gold) if gold else None,
             rr=next((1/i for i,x in enumerate(ids,1) if x in gold),0) if gold else None))
    pos=[r for r in rows if r["expected"]]
    neg=[r for r in rows if not r["expected"]]
    return dict(recall=sum(r["recall"] for r in pos)/len(pos),
                mrr=sum(r["rr"] for r in pos)/len(pos),
                negative_abstention=sum(not r["hits"] for r in neg)/len(neg),cases=rows)

def select(prepared):
    candidates=[]
    for accept,band,weight in product((.78,.80,.82,.84,.86,.88,.90),(.02,.04,.06), (0,.25,.5)):
        p=Policy(accept,band,weight)
        m=metrics(prepared,p)
        if m["negative_abstention"]>=.75 and m["recall"]>=.5:
            candidates.append((p,m))
    if not candidates: return None
    return max(candidates,key=lambda x:(x[1]["recall"],x[1]["mrr"],x[1]["negative_abstention"],x[0].accept,-x[0].band,-x[0].lexical_weight))

def run(model_dir):
    idx=HybridIndex(E5Encoder(model_dir))
    calibration=prepare(idx,CALIBRATION)
    selected=select(calibration)
    if selected is None: return {"status":"no_policy_meets_calibration_floor"}
    policy,score=selected
    return dict(status="experimental_policy",policy=asdict(policy),calibration=score,
                challenge=metrics(prepare(idx,CASES),policy),
                transfer=metrics(prepare(idx,TRANSFER),policy),
                limitation="assistant-authored small sets; not independent validation or production readiness")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",required=True)
    print(json.dumps(run(p.parse_args().model_dir),ensure_ascii=False,indent=2))
