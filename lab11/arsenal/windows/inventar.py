from dataclasses import dataclass, asdict
import json
import argparse

CAI_SUSPECTE = ("\\Temp\\", "\\Roaming\\")
SUSPECTE_ID = {4625, 1102, 7045}

# A1. Clasa Proces cu câmpurile specifice
@dataclass
class Proces:
    pid: int
    nume: str
    user: str
    cale: str

    # A2. Metoda e_suspect pe Proces
    def e_suspect(self):
        return any(cautat in self.cale for cautat in CAI_SUSPECTE)

# A3. Clasa Eveniment
@dataclass
class Eveniment:
    id: int
    nivel: str
    sursa: str
    cont: str
    mesaj: str

    # A3. Metoda e_suspect pe Eveniment
    def e_suspect(self):
        return self.id in SUSPECTE_ID or self.nivel == "critical"

    # Optionalul. Metoda explica() pe Eveniment
    def explica(self):
        dict_explicatii = {
            4625: "brute force",
            1102: "jurnal șters",
            7045: "serviciu nou"
        }
        return dict_explicatii.get(self.id, "normal")

# A4. Le încarci din JSON
def procese_din_json(cale):
    with open(cale, encoding="utf-8") as f:
        return [Proces(**d) for d in json.load(f)]

def evenimente_din_json(cale):
    with open(cale, encoding="utf-8") as f:
        return [Eveniment(**d) for d in json.load(f)]

# B1. Inventar, o clasă-container
@dataclass
class Inventar:
    procese: list

    # B1. Constructor alternativ din_json
    @classmethod
    def din_json(cls, cale):
        with open(cale, encoding="utf-8") as f:
            return cls([Proces(**d) for d in json.load(f)])

    def __len__(self):
        return len(self.procese)

    # B2. Metodele de interogare: suspecte()
    def suspecte(self):
        return [p for p in self.procese if p.e_suspect()]

    # B2. Metodele de interogare: pe_user()
    def pe_user(self):
        grupate = {}
        for p in self.procese:
            grupate.setdefault(p.user, []).append(p.nume)
        return grupate

    # Optionalul. Metoda scor() pe Inventar
    def scor(self, evenimente_alarma):
        return len(self.suspecte()) + len(evenimente_alarma)

# B3. Raportul JSON, din obiecte
def main():
    p = argparse.ArgumentParser()
    p.add_argument("capturi")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    inv = Inventar.din_json(a.capturi + "/procese.json")
    ev = evenimente_din_json(a.capturi + "/evenimente.json")
    alarma = [e for e in ev if e.e_suspect()]

    risc_total = inv.scor(alarma)

    if a.json:
        raport = {
            "scor_risc": risc_total,
            "procese_suspecte": [asdict(p) for p in inv.suspecte()],
            "evenimente_alarma": [asdict(e) for e in alarma]
        }
        print(json.dumps(raport, indent=2))
    else:
        print(f"Scor de risc total: {risc_total}")
        print(f"Procese: {len(inv)} | suspecte: {len(inv.suspecte())}")
        for p in inv.suspecte():
            print(f"  [{p.pid}] {p.nume}  ({p.user})  {p.cale}")
        
        print(f"Evenimente: {len(ev)} | alarma: {len(alarma)}")
        for e in alarma:
            print(f"  {e.id} [{e.nivel}] {e.cont}: {e.mesaj} -> Explicație: {e.explica()}")

if __name__ == "__main__":
    main()