"""A fala direta escolhe o leitor de telas ativo: NVDA primeiro, depois JAWS."""
from financeiro.fala import Fala


class _Jaws:
    def __init__(self):
        self.ditas = []

    def SayString(self, texto, cortar):
        self.ditas.append((texto, cortar))
        return True


class _Nvda:
    def __init__(self):
        self.ditas = []

    def nvdaController_speakText(self, texto):
        self.ditas.append(texto)
        return 0

    def nvdaController_cancelSpeech(self):
        return 0


def _fala(monkeypatch, nvda, jaws):
    f = Fala()
    f.lib = nvda
    monkeypatch.setattr(f, "_nvda_ativo", lambda: nvda is not None)
    monkeypatch.setattr(f, "_jaws", lambda: jaws)
    return f


def test_sem_nenhum_leitor_fica_em_silencio(monkeypatch):
    f = _fala(monkeypatch, None, None)
    assert not f.ativa()
    f.falar("oi")  # nao pode falhar


def test_usa_o_jaws_quando_o_nvda_nao_esta_rodando(monkeypatch):
    jaws = _Jaws()
    f = _fala(monkeypatch, None, jaws)
    f.falar("Copiado: ok", True)
    assert f.leitor == "jaws"
    texto, cortar = jaws.ditas[0]
    assert texto.strip() == "Copiado: ok" and cortar is True


def test_nvda_tem_prioridade_sobre_o_jaws(monkeypatch):
    jaws, nvda = _Jaws(), _Nvda()
    f = _fala(monkeypatch, nvda, jaws)
    f.falar("oi")
    assert f.leitor == "nvda" and nvda.ditas == ["oi"] and not jaws.ditas


def test_erro_no_jaws_nao_derruba_o_app(monkeypatch):
    class Quebrado:
        def SayString(self, *a):
            raise OSError("COM")

    f = _fala(monkeypatch, None, Quebrado())
    f.falar("oi")  # nao pode falhar
