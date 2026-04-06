# Arbol Genealogico - Motor de Inferencia

Practica de **Modelos de Inteligencia Artificial** basada en un sistema experto con `experta` para deducir parentescos en un arbol genealogico.

## Que hace este proyecto

Este programa permite:

- Registrar personas y relaciones de progenitor.
- Inferir automaticamente:
  - Abuelos/as
  - Hermanos/as
  - Tios/as
  - Primos/as
- Consultar resultados desde un menu interactivo.
- Agregar nuevos miembros y recalcular inferencias.

## Reglas de inferencia implementadas

1. **Abuelo/a**: si A es progenitor de B y B es progenitor de C, entonces A es abuelo/a de C.
2. **Hermano/a**: si A y B tienen el mismo progenitor y A != B, entonces son hermanos.
3. **Tio/a**: si A es hermano de B y B es progenitor de C, entonces A es tio/a de C.
4. **Primo/a**: si el progenitor de A y el progenitor de B son hermanos, entonces A y B son primos.

## Estructura principal

- `arbol_genealogico_alfonso.py`: archivo principal con:
  - Definicion de hechos (`Fact`)
  - Motor de reglas (`KnowledgeEngine`)
  - Base de conocimiento inicial
  - Menu de consultas e insercion de nuevos miembros

## Requisitos

- Python 3.9+ (recomendado)
- Libreria `experta`

Instalacion:

```bash
pip install experta
```

## Como ejecutar

Desde la carpeta del proyecto:

```bash
python arbol_genealogico_alfonso.py
```

## Menu disponible

- `1` Consultar Abuelos
- `2` Consultar Hermanos
- `3` Consultar Tios
- `4` Consultar Primos
- `5` Informe de Inteligencia (hechos derivados)
- `6` Agregar nuevo miembro
- `0` Salir

## Ejemplo rapido de uso

1. Ejecuta el programa.
2. Elige una opcion (por ejemplo, `1` para abuelos).
3. Escribe el nombre de una persona.
4. Revisa la relacion inferida por el motor.
5. Prueba la opcion `6` para agregar miembros y volver a consultar.

## Objetivo academico

Esta practica demuestra el uso de:

- Representacion de conocimiento con hechos.
- Razonamiento simbolico basado en reglas.
- Encadenamiento de inferencias en un sistema experto.

---

