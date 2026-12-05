import json, os, time, datetime, urllib.request

CODES = ["PL", "PD", "SA", "BL1", "FL1", "DED", "PPL", "ELC", "BSA", "CL", "WC", "EC"]
auto = os.environ.get("FOOTBALL_API_KEY", "").strip()
cle = auto or input("Colle ta clé API puis appuie sur Entrée : ").strip()
aujourdhui = datetime.date.today().isoformat()
joues, a_venir, dernier = [], [], ""

for code in CODES:
    url = f"https://api.football-data.org/v4/competitions/{code}/matches"
    try:
        req = urllib.request.Request(url, headers={"X-Auth-Token": cle})
        with urllib.request.urlopen(req, timeout=30) as r:
            matchs = json.load(r)["matches"]
        nom = code
        for m in matchs:
            a, b = m["homeTeam"].get("name"), m["awayTeam"].get("name")
            if not a or not b:
                continue
            nom = (m.get("competition") or {}).get("name", code)
            x = {"equipe1": a, "equipe2": b, "date": m["utcDate"][:10], "competition": nom}
            s = m["score"]["fullTime"]
            if m["status"] == "FINISHED" and s["home"] is not None:
                joues.append({**x, "score1": s["home"], "score2": s["away"]})
                dernier = max(dernier, x["date"])
            elif m["status"] in ("SCHEDULED", "TIMED") and x["date"] >= aujourdhui:
                a_venir.append({**x, "sport": "football"})
        print("OK :", nom)
    except Exception as e:
        print("Échec :", code, e)
    time.sleep(7)  # offre gratuite : nombre de requêtes par minute limité

if joues:
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees.json")
    data = {"meta": {"source": "football-data.org", "mis_a_jour": dernier},
            "football": joues, "a_venir": a_venir}
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"{len(joues)} résultats et {len(a_venir)} matchs à venir enregistrés dans {chemin}")
else:
    print("Aucun résultat reçu : donnees.json n'a pas été modifié. Vérifie ta clé et ta connexion.")
    if auto:
        raise SystemExit(1)
if not auto:
    input("Appuie sur Entrée pour fermer.")
