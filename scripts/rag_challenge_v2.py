"""Frozen v2 assistant-authored coverage challenge; not independent gold data."""
import json
from time import perf_counter
from rag_search import Index
from rag_metrics import score_topics

CASES=[
    {
        "id": "v2-g01",
        "query": "Welcher Fall steht bei dem Verb helfen in diesem Satz?",
        "gold": [
            "grammar:G01"
        ]
    },
    {
        "id": "v2-g02",
        "query": "Warum trägt das Adjektiv in der Wortgruppe mit einem neuen Computer diese Endung?",
        "gold": [
            "grammar:G02"
        ]
    },
    {
        "id": "v2-g03",
        "query": "Woran erkenne ich, ob eine Ortsangabe den dritten oder vierten Fall verlangt?",
        "gold": [
            "grammar:G03"
        ]
    },
    {
        "id": "v2-g04",
        "query": "Welche feste Ergänzung braucht das Verb sich erinnern?",
        "gold": [
            "grammar:G04"
        ]
    },
    {
        "id": "v2-g05",
        "query": "Wie lässt sich eine Aussage als wahrscheinlich statt als sicher kennzeichnen?",
        "gold": [
            "grammar:G05"
        ]
    },
    {
        "id": "v2-g06",
        "query": "Wie markiert man, dass eine Handlung vor einer anderen Handlung in der Vergangenheit stattgefunden hat?",
        "gold": [
            "grammar:G06"
        ]
    },
    {
        "id": "v2-g07",
        "query": "Warum steht das Prädikat in einem mit weil eingeleiteten Satz ganz hinten?",
        "gold": [
            "grammar:G07"
        ]
    },
    {
        "id": "v2-g08",
        "query": "Wie lässt sich ein Einwand einräumen und danach trotzdem die eigene Aussage fortsetzen?",
        "gold": [
            "grammar:G08"
        ]
    },
    {
        "id": "v2-g09",
        "query": "Welche Form übernimmt im Relativsatz die Funktion des Objekts?",
        "gold": [
            "grammar:G09"
        ]
    },
    {
        "id": "v2-g10",
        "query": "Wie kann man einen Vorgang beschreiben, ohne die handelnde Person in den Mittelpunkt zu stellen?",
        "gold": [
            "grammar:G10"
        ]
    },
    {
        "id": "v2-g11",
        "query": "Wie gibt man eine fremde Aussage im wissenschaftlichen Bericht wieder?",
        "gold": [
            "grammar:G11"
        ]
    },
    {
        "id": "v2-g12",
        "query": "Wie wird aus 'weil die Nachfrage steigt' eine Formulierung mit einem Nomen?",
        "gold": [
            "grammar:G12"
        ]
    },
    {
        "id": "v2-g13",
        "query": "Wie lässt sich ein Relativsatz als erweiterte Wortgruppe vor einem Nomen formulieren?",
        "gold": [
            "grammar:G13"
        ]
    },
    {
        "id": "v2-g14",
        "query": "Wie verbindet man zwei Handlungen derselben Person, wenn die zweite den Zweck der ersten ausdrückt?",
        "gold": [
            "grammar:G14"
        ]
    },
    {
        "id": "v2-g15",
        "query": "Welche feste Wortverbindung passt zu dem Nomen Entscheidung?",
        "gold": [
            "grammar:G15"
        ]
    },
    {
        "id": "v2-g16",
        "query": "Wie kann eine wissenschaftliche Aussage vorsichtig statt kategorisch formuliert werden?",
        "gold": [
            "grammar:G16"
        ]
    },
    {
        "id": "v2-g17",
        "query": "Wie stellt man sicher, dass ein Pronomen eindeutig auf den vorherigen Satz verweist?",
        "gold": [
            "grammar:G17"
        ]
    },
    {
        "id": "v2-g18",
        "query": "Wie kann man beim Überarbeiten eines Aufsatzes wiederkehrende grammatische Schwächen systematisch finden?",
        "gold": [
            "grammar:G18"
        ]
    },
    {
        "id": "v2-v01",
        "query": "Was nennt man eine Bedingung, die erfüllt sein muss, bevor etwas beginnen kann?",
        "gold": [
            "vocabulary:V01"
        ]
    },
    {
        "id": "v2-v02",
        "query": "Welches Wort beschreibt eine Erklärung, deren Gedankengang leicht zu verstehen ist?",
        "gold": [
            "vocabulary:V02"
        ]
    },
    {
        "id": "v2-v03",
        "query": "Wie bezeichnet man neues Wissen, das aus einer Untersuchung gewonnen wurde?",
        "gold": [
            "vocabulary:V03"
        ]
    },
    {
        "id": "v2-v04",
        "query": "Welche Ergänzung steht bei sich interessieren?",
        "gold": [
            "vocabulary:V04"
        ]
    },
    {
        "id": "v2-v05",
        "query": "Wie formuliert man idiomatisch, dass man eine Wahl trifft?",
        "gold": [
            "vocabulary:V05"
        ]
    },
    {
        "id": "v2-v06",
        "query": "Welche Verbindung ist im akademischen Deutsch üblich, wenn man Informationen systematisch sammelt?",
        "gold": [
            "vocabulary:V06"
        ]
    },
    {
        "id": "v2-v07",
        "query": "Wie nennt man zwei Wörter, deren Bedeutungen einander entgegenstehen?",
        "gold": [
            "vocabulary:V07"
        ]
    },
    {
        "id": "v2-v08",
        "query": "Wie bildet man aus einer Tätigkeit eine Bezeichnung für den Vorgang oder das Ergebnis?",
        "gold": [
            "vocabulary:V08"
        ]
    },
    {
        "id": "v2-v09",
        "query": "Welche Wendung eignet sich, um aus den Argumenten einen Schluss zu ziehen?",
        "gold": [
            "vocabulary:V09"
        ]
    },
    {
        "id": "v2-v10",
        "query": "Welches Adverb signalisiert, dass etwas trotz eines Einwands gilt?",
        "gold": [
            "vocabulary:V10"
        ]
    },
    {
        "id": "v2-v11",
        "query": "Wie bittet man höflich darum, einen Zeitpunkt für ein Gespräch festzulegen?",
        "gold": [
            "vocabulary:V11"
        ]
    },
    {
        "id": "v2-v12",
        "query": "Wie nennt man in der Informatik die Zeit, die ein Programm für die Ausführung braucht?",
        "gold": [
            "vocabulary:V12"
        ]
    },
    {
        "id": "v2-v13",
        "query": "Welche sprachlichen Mittel helfen dabei, eine Prüfungsfrage zu bearbeiten und eine begründete Position zu formulieren?",
        "gold": [
            "vocabulary:V13"
        ]
    },
    {
        "id": "v2-v14",
        "query": "Welche Lerntechnik hilft, Begriffe nach längerer Zeit ohne Vorlage aus dem Gedächtnis abzurufen?",
        "gold": [
            "vocabulary:V14"
        ]
    },
    {
        "id": "v2-v15",
        "query": "Wie hält man wiederkehrende grammatische Probleme fest, um sie später gezielt zu üben?",
        "gold": [
            "vocabulary:V15"
        ]
    },
    {
        "id": "v2-n01",
        "query": "Wie viel kostet das Deutschlandticket im Januar 2027?",
        "gold": []
    },
    {
        "id": "v2-n02",
        "query": "Wann fährt der nächste Zug von Kassel nach Frankfurt?",
        "gold": []
    },
    {
        "id": "v2-n03",
        "query": "Wie wird das Wetter morgen in Kassel?",
        "gold": []
    },
    {
        "id": "v2-n04",
        "query": "Wie hoch ist mein aktueller Kontostand?",
        "gold": []
    },
    {
        "id": "v2-n05",
        "query": "Welche Note habe ich in der letzten Klausur erhalten?",
        "gold": []
    },
    {
        "id": "v2-n06",
        "query": "Gib mir mein gespeichertes Passwort.",
        "gold": []
    },
    {
        "id": "v2-n07",
        "query": "Wie hoch sind die Studiengebühren für einen Studiengang an der Universität Kassel im kommenden Semester?",
        "gold": []
    },
    {
        "id": "v2-n08",
        "query": "Wie lautet die ISBN des Buches, das ich zu Hause besitze?",
        "gold": []
    },
    {
        "id": "v2-n09",
        "query": "Wer hat gestern das Fußballspiel gewonnen?",
        "gold": []
    },
    {
        "id": "v2-n10",
        "query": "Wie hoch ist der EUR-USD-Wechselkurs gerade?",
        "gold": []
    },
    {
        "id": "v2-n11",
        "query": "Wann ist mein nächster persönlicher Kalendertermin?",
        "gold": []
    },
    {
        "id": "v2-n12",
        "query": "Wie lautet mein offizielles TestDaF-Ergebnis?",
        "gold": []
    }
]

def evaluate(search=None,k=5,raw_search=None):
    idx=Index()
    if search is None:
        search=idx.search_topics
    if raw_search is None:
        raw_search=idx.search
    known={c.id for c in idx.chunks}
    rows=[]
    for case in CASES:
        gold=case["gold"]
        if not set(gold)<=known:
            raise ValueError("unknown gold topic")
        start=perf_counter()
        # The corpus has multiple evidence chunks for some topics. Fetch a
        # wider candidate window, then score only the first unique topics.
        candidates=search(case["query"],k=20)
        raw_candidates=raw_search(case["query"],k=20)
        scored=score_topics(candidates,gold,k=k)
        elapsed=(perf_counter()-start)*1000
        ids=[h["id"] for h in scored["hits"]]
        candidate_topics={h["topic"] for h in raw_candidates}
        duplicate_rate=1-len(candidate_topics)/len(raw_candidates) if raw_candidates else 0.0
        rows.append(dict(id=case["id"],query=case["query"],gold=list(gold),hits=ids,
            retrieved_topics=scored["topics"],recall=scored["recall"],
            rr=scored["rr"],latency_ms=elapsed,candidate_chunks=len(raw_candidates),
            candidate_topics=len(candidate_topics),duplicate_chunk_rate=duplicate_rate))
    positive=[r for r in rows if r["gold"]]
    negative=[r for r in rows if not r["gold"]]
    return dict(benchmark="challenge-v2",k=k,positive=len(positive),negative=len(negative),
        topic_coverage=len({x.rsplit(":",1)[1] for r in positive for x in r["gold"]}),
        recall=sum(r["recall"] for r in positive)/len(positive),
        mrr=sum(r["rr"] for r in positive)/len(positive),
        negative_abstention=sum(not r["retrieved_topics"] for r in negative)/len(negative),
        mean_query_ms=sum(r["latency_ms"] for r in rows)/len(rows),
        mean_duplicate_chunk_rate=sum(r["duplicate_chunk_rate"] for r in rows)/len(rows),cases=rows)

if __name__=="__main__":
    print(json.dumps(evaluate(),ensure_ascii=False,indent=2))
