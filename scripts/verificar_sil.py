"""PFDavg do caso base da SIF HI-HI e variantes de arquitetura."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aegis.sil import HORAS_POR_ANO, faixa_sil, sif_hi_hi

if __name__ == "__main__":
    tau = HORAS_POR_ANO
    base = sif_hi_hi()
    total = base.pfd(tau)
    print(f"{base.nome}\nproof test a cada 12 meses\n")
    for s in base.subsistemas:
        p = base.parcelas(tau)[s.nome]
        print(f"  {s.nome:<10}{s.votacao}  {p:.2e}  {100 * p / total:3.0f} %")
    print(f"  {'total':<16}{total:.2e}  faixa SIL {faixa_sil(total)}")
    print(f"  {'metodo exato':<16}{base.pfd_exata(tau):.2e}\n")
    print("variantes")
    for nome, kw in (("logica 1oo2", {"logica": "1oo2"}),
                     ("uma valvula", {"valvulas": "1oo1"}),
                     ("um transmissor", {"sensores": "1oo1"}),
                     ("sensores 1oo2", {"sensores": "1oo2"})):
        p = sif_hi_hi(**kw).pfd(tau)
        print(f"  {nome:<16}{p:.2e}  faixa SIL {faixa_sil(p)}")
