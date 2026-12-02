"""Fictional demo data for the Martin household.

Everything here is invented: the family (Alex and Sam Martin), the suppliers,
the school and every amount. The repository never needs real data; this
module writes a small, deterministic document set that tests, the demo and
the benchmark can rely on.

Documents are plain text files with a short header block::

    ---
    title: Water bill, October 2026
    space: household
    language: ca
    ---
    Body text...
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FixtureDocument:
    """One fictional document, before it is written to disk."""

    space: str
    filename: str
    title: str
    language: str
    body: str

    def render(self) -> str:
        header = f"---\ntitle: {self.title}\nspace: {self.space}\nlanguage: {self.language}\n---\n"
        return header + self.body.strip() + "\n"


DOCUMENTS: tuple[FixtureDocument, ...] = (
    FixtureDocument(
        space="household",
        filename="water_bill_2026_10_ca.md",
        title="Water bill, October 2026",
        language="ca",
        body="""
Aigua Clara Serveis (empresa fictícia)
Factura d'aigua núm. AC-2026-1042

Titular: Alex Martin
Període de facturació: de l'1 de setembre al 31 d'octubre de 2026
Consum: 14 metres cúbics

Import total: 38,60 euros, IVA inclòs.
Data de càrrec: 15 de novembre de 2026.

El consum ha baixat un 8 per cent respecte al mateix període de l'any passat.
Recordeu revisar el comptador si observeu un consum anormal.
""",
    ),
    FixtureDocument(
        space="household",
        filename="electricity_bill_2026_11_es.md",
        title="Electricity bill, November 2026",
        language="es",
        body="""
Luz Serena Energía (empresa ficticia)
Factura de electricidad n.º LS-2026-7781

Titular: Sam Martin
Periodo de facturación: del 1 al 30 de noviembre de 2026
Potencia contratada: 4,6 kW
Consumo: 212 kWh

Importe total: 61,35 euros, IVA incluido.
Fecha de cargo: 5 de diciembre de 2026.

El consumo en horas punta representa el 31 por ciento del total.
Consejo: programe la lavadora en horas valle para reducir la factura.
""",
    ),
    FixtureDocument(
        space="household",
        filename="electricity_bill_2026_10_en.md",
        title="Electricity bill, October 2026",
        language="en",
        body="""
Serene Light Energy (fictional company)
Electricity bill no. LS-2026-6904

Account holder: Sam Martin
Billing period: 1 to 31 October 2026
Contracted power: 4.6 kW
Consumption: 188 kWh

Total amount: 54.10 euros, VAT included.
Payment date: 5 November 2026.

Off-peak consumption was 52 percent of the total this month.
""",
    ),
    FixtureDocument(
        space="household",
        filename="rental_contract_es.md",
        title="Rental contract",
        language="es",
        body="""
Contrato de arrendamiento de vivienda (documento ficticio)

Arrendador: Inmobiliaria Ejemplo S.L. (empresa ficticia)
Arrendatarios: Alex Martin y Sam Martin

Duración: cinco años desde el 1 de septiembre de 2024.
Renta mensual: 1.150 euros, actualizable cada año según el índice oficial.
Fianza: dos mensualidades.

Preaviso: los arrendatarios pueden dejar la vivienda avisando con 30 días de antelación
una vez cumplidos los primeros seis meses.

Mascotas: se permiten animales de compañía con aviso previo al arrendador.
Reparaciones: las pequeñas reparaciones por el uso diario corren a cargo de los arrendatarios.
""",
    ),
    FixtureDocument(
        space="household",
        filename="boiler_maintenance_en.md",
        title="Boiler maintenance report",
        language="en",
        body="""
Warm Home Technical Services (fictional company)
Annual boiler maintenance report

Date of visit: 12 October 2026
Result: the gas boiler passed the annual inspection.
Pressure was low (0.8 bar) and was refilled to 1.4 bar.

Next mandatory inspection: October 2027.
If the pressure drops below 1 bar again, refill it using the blue tap under the boiler.
""",
    ),
    FixtureDocument(
        space="school",
        filename="school_calendar_ca.md",
        title="School calendar 2026-2027",
        language="ca",
        body="""
Escola Pins Blaus (escola fictícia)
Calendari escolar del curs 2026-2027

Inici de curs: 8 de setembre de 2026.
Vacances de Nadal: del 22 de desembre de 2026 al 7 de gener de 2027.
Setmana Santa: del 29 de març al 5 d'abril de 2027.
Final de curs: 22 de juny de 2027.

Dies de lliure disposició: 4 de desembre de 2026 i 12 de febrer de 2027.
La reunió de famílies del primer trimestre és el 10 de desembre a les 17.30.
""",
    ),
    FixtureDocument(
        space="school",
        filename="school_trip_authorisation_ca.md",
        title="School trip authorisation",
        language="ca",
        body="""
Escola Pins Blaus (escola fictícia)
Autorització de sortida: visita al museu de la ciència

Data de la sortida: 18 de desembre de 2026.
Sortida a les 9.00 i tornada a les 16.30.
Preu: 14 euros, que inclou el transport i l'entrada.

Cal retornar l'autorització signada abans del 11 de desembre.
Els alumnes han de portar dinar i aigua.
""",
    ),
    FixtureDocument(
        space="school",
        filename="school_lunch_fees_es.md",
        title="School lunch fees",
        language="es",
        body="""
Escola Pins Blaus (escuela ficticia)
Comedor escolar: cuotas del curso 2026-2027

Cuota mensual del comedor: 132 euros.
Día suelto: 8,20 euros.
Las bajas del comedor se comunican antes del día 25 del mes anterior.

El menú de diciembre incluye una opción vegetariana todos los días.
""",
    ),
    FixtureDocument(
        space="travel",
        filename="trip_lisbon_itinerary_en.md",
        title="Lisbon trip itinerary",
        language="en",
        body="""
Martin family trip to Lisbon (fictional itinerary)

Outbound flight: 27 December 2026, departs 08:40, arrives 09:55 local time.
Return flight: 2 January 2027, departs 18:20.
Hotel: Hotel Azulejo Imaginário (fictional), check-in from 15:00, breakfast included.

Plans: tram ride on 28 December, aquarium on 29 December, New Year's Eve by the river.
Booking reference for the hotel: TRIP-DEMO-001.
""",
    ),
    FixtureDocument(
        space="travel",
        filename="travel_insurance_es.md",
        title="Travel insurance",
        language="es",
        body="""
Seguros Viaje Tranquilo (aseguradora ficticia)
Póliza de seguro de viaje familiar

Asegurados: Alex Martin y Sam Martin.
Vigencia: del 27 de diciembre de 2026 al 2 de enero de 2027.
Cobertura de equipaje: hasta 1.000 euros.
Cancelación del viaje: cubierta por enfermedad grave con justificante médico.

En caso de incidencia, abra un parte desde la aplicación
de la aseguradora en las 48 horas siguientes.
""",
    ),
    FixtureDocument(
        space="family",
        filename="weekly_planning_en.md",
        title="Weekly family planning",
        language="en",
        body="""
Martin household weekly planning (fictional)

Monday: Alex cooks, Sam does the school run. Recycling bins go out at 20:00.
Tuesday: swimming lesson at 18:00, Sam takes the kids.
Wednesday: Alex works late, leftovers for dinner.
Thursday: groceries delivery between 19:00 and 21:00.
Friday: pizza night.
Weekend: Saturday market in the morning, Sunday free.
""",
    ),
)


def generate(out_dir: Path) -> list[Path]:
    """Write the fictional documents under ``out_dir/<space>/`` and return their paths.

    The output is deterministic, so running it twice gives identical files.
    """
    written: list[Path] = []
    for doc in DOCUMENTS:
        target = out_dir / doc.space / doc.filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(doc.render(), encoding="utf-8")
        written.append(target)
    return written
