# Autor: Alfonso Luque Sanchez
# 2026-04-06


"""
PRÁCTICA: MOTOR DE INFERENCIA GENEALÓGICO DINÁMICO
Asignatura: Modelos de Inteligencia Artificial
Sistema Experto interactivo para deducir relaciones de parentesco.
"""

from experta import Fact, KnowledgeEngine, MATCH, Rule, TEST


# ─────────────────────────────────────────────
# HECHOS (Facts)
# ─────────────────────────────────────────────

class Persona(Fact):
    """Hecho básico: nombre y sexo de una persona."""
    # nombre: str, sexo: "H" | "M"
    pass

class EsProgenitorDe(Fact):
    """Hecho básico: progenitor -> hijo."""
    # progenitor: str, hijo: str
    pass

# ── Hechos DERIVADOS (deducidos por el motor) ──

class EsAbueloDe(Fact):
    """Deducido: abuelo/a -> nieto/a."""
    # abuelo: str, nieto: str
    pass

class EsHermanoDe(Fact):
    """Deducido: hermano/a <-> hermano/a (par ordenado)."""
    # persona: str, hermano: str
    pass

class EsTioDe(Fact):
    """Deducido: tío/a -> sobrino/a."""
    # tio: str, sobrino: str
    pass

class EsPrimoDe(Fact):
    """Deducido: primo/a <-> primo/a."""
    # persona: str, primo: str
    pass


# ─────────────────────────────────────────────
# MOTOR DE INFERENCIA
# ─────────────────────────────────────────────

class ArbolGenealogico(KnowledgeEngine):

    # ── Regla 1: Abuelo/a ─────────────────────────────────────────────────
    # Si A es progenitor de B, y B es progenitor de C → A es abuelo/a de C
    @Rule(EsProgenitorDe(progenitor=MATCH.a, hijo=MATCH.b),
          EsProgenitorDe(progenitor=MATCH.b, hijo=MATCH.c))
    def deducir_abuelo(self, a, b, c):
        self.declare(EsAbueloDe(abuelo=a, nieto=c))

    # ── Regla 2: Hermanos/as ──────────────────────────────────────────────
    # Si A y B tienen el mismo progenitor, y A ≠ B → son hermanos
    @Rule(EsProgenitorDe(progenitor=MATCH.p, hijo=MATCH.a),
          EsProgenitorDe(progenitor=MATCH.p, hijo=MATCH.b),
          TEST(lambda a, b: a != b))
    def deducir_hermanos(self, p, a, b):
        self.declare(EsHermanoDe(persona=a, hermano=b))

    # ── Regla 3: Tío/a ────────────────────────────────────────────────────
    # Si A es hermano/a de B, y B es progenitor de C → A es tío/a de C
    @Rule(EsHermanoDe(persona=MATCH.a, hermano=MATCH.b),
          EsProgenitorDe(progenitor=MATCH.b, hijo=MATCH.c))
    def deducir_tio(self, a, b, c):
        self.declare(EsTioDe(tio=a, sobrino=c))

    # ── Regla 4: Primos/as (Reto) ─────────────────────────────────────────
    # Si el progenitor de A y el progenitor de B son hermanos → A y B son primos
    # (Encadenamiento: depende de que la regla de Hermanos se haya ejecutado)
    @Rule(EsProgenitorDe(progenitor=MATCH.pa, hijo=MATCH.a),
          EsProgenitorDe(progenitor=MATCH.pb, hijo=MATCH.b),
          EsHermanoDe(persona=MATCH.pa, hermano=MATCH.pb),
          TEST(lambda a, b: a != b))
    def deducir_primos(self, pa, pb, a, b):
        self.declare(EsPrimoDe(persona=a, primo=b))


# ─────────────────────────────────────────────
# BASE DE CONOCIMIENTO INICIAL
# ─────────────────────────────────────────────

# Datos básicos del árbol de prueba
PERSONAS_INICIAL = [
    ("Antonio", "H"),
    ("Ana",     "M"),
    ("Juan",    "H"),
    ("Maria",   "M"),
    ("Pedro",   "H"),
    ("Laura",   "M"),
]

PROGENITORES_INICIAL = [
    ("Antonio", "Juan"),
    ("Antonio", "Maria"),
    ("Ana",     "Juan"),
    ("Ana",     "Maria"),
    ("Juan",    "Pedro"),
    ("Maria",   "Laura"),
]

# Estado mutable del árbol (se amplía con la opción 6)
personas      = list(PERSONAS_INICIAL)
progenitores  = list(PROGENITORES_INICIAL)


# ─────────────────────────────────────────────
# FUNCIÓN: construir y ejecutar el motor
# ─────────────────────────────────────────────

def ejecutar_motor():
    """Realiza el ciclo reset -> declare -> run y devuelve el motor con todos los hechos."""
    motor = ArbolGenealogico()
    motor.reset()

    for nombre, sexo in personas:
        motor.declare(Persona(nombre=nombre, sexo=sexo))

    for prog, hijo in progenitores:
        motor.declare(EsProgenitorDe(progenitor=prog, hijo=hijo))

    motor.run()
    return motor


# ─────────────────────────────────────────────
# HELPERS para obtener sexo y título
# ─────────────────────────────────────────────

def sexo_de(nombre):
    for n, s in personas:
        if n.lower() == nombre.lower():
            return s
    return "H"  # por defecto

def titulo_abuelo(nombre):
    return "Abuelo" if sexo_de(nombre) == "H" else "Abuela"

def titulo_hermano(nombre):
    return "Hermano" if sexo_de(nombre) == "H" else "Hermana"

def titulo_tio(nombre):
    return "Tío" if sexo_de(nombre) == "H" else "Tía"

def titulo_primo(nombre):
    return "Primo" if sexo_de(nombre) == "H" else "Prima"


# ─────────────────────────────────────────────
# OPCIONES DEL MENÚ
# ─────────────────────────────────────────────

def consultar_abuelos(motor):
    nombre = input("\n  Nombre de la persona: ").strip()
    resultado = [f.get("abuelo") for f in motor.facts.values()
                 if isinstance(f, EsAbueloDe) and f.get("nieto", "").lower() == nombre.lower()]
    if resultado:
        print(f"\n  Abuelos/as de {nombre}:")
        for ab in resultado:
            print(f"    · {titulo_abuelo(ab)}: {ab}")
    else:
        print(f"\n  No se encontraron abuelos para '{nombre}'.")


def consultar_hermanos(motor):
    nombre = input("\n  Nombre de la persona: ").strip()
    # Evitar duplicados usando un set
    vistos = set()
    resultado = []
    for f in motor.facts.values():
        if isinstance(f, EsHermanoDe) and f.get("persona", "").lower() == nombre.lower():
            h = f.get("hermano")
            if h not in vistos:
                vistos.add(h)
                resultado.append(h)
    if resultado:
        print(f"\n  Hermanos/as de {nombre}:")
        for h in resultado:
            print(f"    · {titulo_hermano(h)}: {h}")
    else:
        print(f"\n  No se encontraron hermanos para '{nombre}'.")


def consultar_tios(motor):
    nombre = input("\n  Nombre de la persona: ").strip()
    vistos = set()
    resultado = []
    for f in motor.facts.values():
        if isinstance(f, EsTioDe) and f.get("sobrino", "").lower() == nombre.lower():
            t = f.get("tio")
            if t not in vistos:
                vistos.add(t)
                resultado.append(t)
    if resultado:
        print(f"\n  Tíos/as de {nombre}:")
        for t in resultado:
            print(f"    · {titulo_tio(t)}: {t}")
    else:
        print(f"\n  No se encontraron tíos para '{nombre}'.")


def consultar_primos(motor):
    nombre = input("\n  Nombre de la persona: ").strip()
    vistos = set()
    resultado = []
    for f in motor.facts.values():
        if isinstance(f, EsPrimoDe) and f.get("persona", "").lower() == nombre.lower():
            p = f.get("primo")
            if p not in vistos:
                vistos.add(p)
                resultado.append(p)
    if resultado:
        print(f"\n  Primos/as de {nombre}:")
        for p in resultado:
            print(f"    · {titulo_primo(p)}: {p}")
    else:
        print(f"\n  No se encontraron primos para '{nombre}'.")


def informe_inteligencia(motor):
    print("\n  ══════════════════════════════════════════")
    print("   INFORME DE INTELIGENCIA — Hechos Derivados")
    print("  ══════════════════════════════════════════")

    abuelos   = [(f.get("abuelo"), f.get("nieto"))   for f in motor.facts.values() if isinstance(f, EsAbueloDe)]
    hermanos  = [(f.get("persona"), f.get("hermano")) for f in motor.facts.values() if isinstance(f, EsHermanoDe)]
    tios      = [(f.get("tio"), f.get("sobrino"))    for f in motor.facts.values() if isinstance(f, EsTioDe)]
    primos    = [(f.get("persona"), f.get("primo"))  for f in motor.facts.values() if isinstance(f, EsPrimoDe)]

    print(f"\n  Relaciones de Abuelo/a ({len(abuelos)}):")
    for ab, ni in abuelos:
        print(f"    {ab} es {titulo_abuelo(ab).lower()} de {ni}")

    print(f"\n  Relaciones de Hermano/a ({len(hermanos)}):")
    for pe, he in hermanos:
        print(f"    {pe} es {titulo_hermano(pe).lower()} de {he}")

    print(f"\n  Relaciones de Tío/a ({len(tios)}):")
    for ti, so in tios:
        print(f"    {ti} es {titulo_tio(ti).lower()} de {so}")

    print(f"\n  Relaciones de Primo/a ({len(primos)}):")
    for pr, pr2 in primos:
        print(f"    {pr} es {titulo_primo(pr).lower()} de {pr2}")


def agregar_miembro():
    print("\n  ── Agregar nuevo miembro ──")
    nombre = input("  Nombre del nuevo miembro: ").strip()
    sexo   = input("  Sexo (H/M): ").strip().upper()
    if sexo not in ("H", "M"):
        print("  Sexo no válido. Se asignará H por defecto.")
        sexo = "H"

    # Mostrar personas actuales
    nombres_actuales = [n for n, _ in personas]
    print(f"  Personas actuales: {', '.join(nombres_actuales)}")
    prog = input("  Nombre del progenitor: ").strip()

    if prog not in nombres_actuales:
        print(f"  '{prog}' no existe en el árbol. Operación cancelada.")
        return

    personas.append((nombre, sexo))
    progenitores.append((prog, nombre))
    print(f"\n  '{nombre}' añadido/a como hijo/a de '{prog}'.")
    print("  El motor re-evaluará el árbol completo en la siguiente consulta.")


# ─────────────────────────────────────────────
# MENÚ PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print("=" * 55)
    print("   MOTOR DE INFERENCIA GENEALÓGICO DINÁMICO")
    print("=" * 55)

    while True:
        # Ciclo reset -> declare -> run en cada iteración
        motor = ejecutar_motor()

        print("\n  MENÚ PRINCIPAL")
        print("  1. Consultar Abuelos")
        print("  2. Consultar Hermanos")
        print("  3. Consultar Tíos")
        print("  4. Consultar Primos")
        print("  5. Informe de Inteligencia")
        print("  6. Agregar nuevo miembro")
        print("  0. Salir")

        opcion = input("\n  Selecciona una opción: ").strip()

        if   opcion == "1": consultar_abuelos(motor)
        elif opcion == "2": consultar_hermanos(motor)
        elif opcion == "3": consultar_tios(motor)
        elif opcion == "4": consultar_primos(motor)
        elif opcion == "5": informe_inteligencia(motor)
        elif opcion == "6": agregar_miembro()
        elif opcion == "0":
            print("\n  Cerrando el sistema. ¡Hasta pronto!\n")
            break
        else:
            print("\n  Opción no válida. Inténtalo de nuevo.")


if __name__ == "__main__":
    main()