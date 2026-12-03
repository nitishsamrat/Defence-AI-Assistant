"""Author the held-out evaluation files.

The expected labels are written here by hand (or by a fixed template whose
expected field is not computed by the resolver). The resolver never reads
these files.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "eval"


def acronym_items() -> list[dict]:
    rows = [
        ("The DAC accorded AoN for the naval proposal.", "AON", "resolved", "Acceptance of Necessity"),
        ("AoN was recorded in the minutes of the meeting.", "AON", "resolved", "Acceptance of Necessity"),
        ("Without AoN the acquisition cannot proceed.", "AON", "resolved", "Acceptance of Necessity"),
        ("The file notes a fresh AoN for helicopters.", "AON", "resolved", "Acceptance of Necessity"),
        ("Staff forwarded AoN papers to the council.", "AON", "resolved", "Acceptance of Necessity"),
        ("A previous AoN covered the radar case.", "AON", "resolved", "Acceptance of Necessity"),
        ("The OEM will provide ToT for the engine line.", "TOT", "resolved", "Transfer of Technology"),
        ("ToT depth is listed in the contract schedule.", "TOT", "resolved", "Transfer of Technology"),
        ("Indian production depends on ToT from the OEM.", "TOT", "resolved", "Transfer of Technology"),
        ("The buyer asked for complete ToT documentation.", "TOT", "resolved", "Transfer of Technology"),
        ("ToT excludes items that stay with the OEM.", "TOT", "resolved", "Transfer of Technology"),
        ("The L1 vendor quoted the lowest commercial price.", "L1", "resolved", "first lowest bidder"),
        ("L1 and L2 bidders were compared on price.", "L1", "resolved", "first lowest bidder"),
        ("The tender identifies L1 after commercial quotes.", "L1", "resolved", "first lowest bidder"),
        ("Only the lowest L1 vendor is called for negotiation.", "L1", "resolved", "first lowest bidder"),
        ("Copy the weights into the L1 cache.", "L1", "unknown", "UNKNOWN"),
        ("The traveller holds an L1 visa.", "L1", "unknown", "UNKNOWN"),
        ("L1 is the name of the cache layer.", "L1", "unknown", "UNKNOWN"),
        ("Enable the L1 cpu feature in firmware.", "L1", "unknown", "UNKNOWN"),
        ("The L2 bidder may match the L1 price.", "L2", "resolved", "second lowest bidder"),
        ("L2 is the second lowest vendor in this tender.", "L2", "resolved", "second lowest bidder"),
        ("The approved GSQR sets the equipment parameters.", "GSQR", "resolved", "General Staff Qualitative Requirements"),
        ("GSQR qualitative requirements were amended.", "GSQR", "resolved", "General Staff Qualitative Requirements"),
        ("Staff wrote the GSQR specification for radios.", "GSQR", "resolved", "General Staff Qualitative Requirements"),
        ("This GSQR lists the staff requirement for range.", "GSQR", "resolved", "General Staff Qualitative Requirements"),
        ("The code on the folder is GSQR.", "GSQR", "unknown", "UNKNOWN"),
        ("GSQR appeared once in the margin.", "GSQR", "unknown", "UNKNOWN"),
        ("Please rename the GSQR file.", "GSQR", "unknown", "UNKNOWN"),
        ("The SQR and QR parameters describe the radio.", "QR", "resolved", "Qualitative Requirements"),
        ("QR means the qualitative requirement in this note.", "QR", "resolved", "Qualitative Requirements"),
        ("Update the QR specification before the trial.", "QR", "resolved", "Qualitative Requirements"),
        ("GSQR and QR are both qualitative requirements here.", "QR", "resolved", "Qualitative Requirements"),
        ("Scan the QR code at the gate.", "QR", "unknown", "UNKNOWN"),
        ("The poster uses a QR barcode.", "QR", "unknown", "UNKNOWN"),
        ("Please share the QR.", "QR", "unknown", "UNKNOWN"),
        ("A quick response QR was printed.", "QR", "unknown", "UNKNOWN"),
        ("The RFP was issued to three vendors.", "RFP", "resolved", "Request for Proposal"),
        ("Vendors must follow the RFP schedule.", "RFP", "resolved", "Request for Proposal"),
        ("An RFP amendment was published yesterday.", "RFP", "resolved", "Request for Proposal"),
        ("The RFI asks vendors for product details.", "RFI", "resolved", "Request for Information"),
        ("An RFI was posted on the portal.", "RFI", "resolved", "Request for Information"),
        ("The DAC approved the categorisation.", "DAC", "resolved", "Defence Acquisition Council"),
        ("Minutes of the DAC were signed.", "DAC", "resolved", "Defence Acquisition Council"),
        ("The TEC checked the technical bids.", "TEC", "resolved", "Technical Evaluation Committee"),
        ("TEC members visited the factory.", "TEC", "resolved", "Technical Evaluation Committee"),
        ("The OEM will supply the radar.", "OEM", "resolved", "Original Equipment Manufacturer"),
        ("A foreign OEM signed the draft.", "OEM", "resolved", "Original Equipment Manufacturer"),
        ("FET will be held in the desert.", "FET", "resolved", "Field Evaluation Trials"),
        ("The FET plan covers summer trials.", "FET", "resolved", "Field Evaluation Trials"),
        ("The bid must meet 50 percent indigenous content IC.", "IC", "resolved", "Indigenous Content"),
        ("IC is the indigenous content of the make portion.", "IC", "resolved", "Indigenous Content"),
        ("Minimum IC for this IDDM case is stated as indigenous content.", "IC", "resolved", "Indigenous Content"),
        ("The IC chip failed during the bench test.", "IC", "unknown", "UNKNOWN"),
        ("Replace the IC on the circuit board.", "IC", "unknown", "UNKNOWN"),
        ("IC was written in the corner.", "IC", "unknown", "UNKNOWN"),
        ("The bidder signed the integrity pact called IP.", "IP", "resolved", "Integrity Pact"),
        ("IP and IPBG are required from each bidder.", "IP", "resolved", "Integrity Pact"),
        ("Open the IP address of the server.", "IP", "unknown", "UNKNOWN"),
        ("Intellectual property is not the same as IP here.", "IP", "unknown", "UNKNOWN"),
        ("SQRs were approved by the committee.", "SQR", "resolved", "Services Qualitative Requirements"),
        ("The SQR must be realistic and verifiable.", "SQR", "resolved", "Services Qualitative Requirements"),
        ("Amend the SQR before the RFP is issued.", "SQR", "resolved", "Services Qualitative Requirements"),
        ("PSQR drafts were shared with industry.", "PSQR", "resolved", "Preliminary Services Qualitative Requirements"),
        ("The PSQR is still preliminary.", "PSQR", "resolved", "Preliminary Services Qualitative Requirements"),
        ("The case may use the FTP route.", "FTP", "resolved", "Fast Track Procedure"),
        ("FTP timelines are shorter than the normal route.", "FTP", "resolved", "Fast Track Procedure"),
        ("Upload the drawing to the FTP server.", "FTP", "unknown", "UNKNOWN"),
        ("DRDO is a stakeholder in the study.", "DRDO", "resolved", "Defence Research and Development Organisation"),
        ("A DRDO representative attended.", "DRDO", "resolved", "Defence Research and Development Organisation"),
        ("SHQ will process the delegated case.", "SHQ", "resolved", "Service Headquarters"),
        ("The SHQ letter is attached.", "SHQ", "resolved", "Service Headquarters"),
        ("The CNC opened the commercial bid.", "CNC", "resolved", "Contract Negotiation Committee"),
        ("CNC members signed the attendance sheet.", "CNC", "resolved", "Contract Negotiation Committee"),
        ("Calibrate the CNC machine before milling.", "CNC", "unknown", "UNKNOWN"),
        ("Buy Indian-IDDM is the first priority category.", "IDDM", "resolved", "Indigenously Designed Developed and Manufactured"),
        ("The IDDM route needs indigenous design.", "IDDM", "resolved", "Indigenously Designed Developed and Manufactured"),
        ("Trials are on an NCNC basis.", "NCNC", "resolved", "No Cost No Commitment"),
        ("The M-ToT proposal covers depot repairs.", "MTOT", "resolved", "Maintenance Transfer of Technology"),
        ("MToT includes obsolescence management.", "MTOT", "resolved", "Maintenance Transfer of Technology"),
        ("EPP may earn a credit score.", "EPP", "resolved", "Enhanced Performance Parameters"),
        ("Delivery is linked to FOPM validation.", "FOPM", "resolved", "First Off Production Model"),
        ("The SoC for this procurement proposal is ready.", "SOC", "resolved", "Statement of Case"),
        ("Attach the SoC to the AoN papers.", "SOC", "resolved", "Statement of Case"),
        ("SoC was mentioned once.", "SOC", "unknown", "UNKNOWN"),
        ("The label says SoC only.", "SOC", "unknown", "UNKNOWN"),
        ("The collegiate accorded AIP for the project.", "AIP", "resolved", "Approved-in-Principle"),
        ("GoI will fund the Make-I prototype.", "GOI", "resolved", "Government of India"),
        ("The AMC covers annual maintenance of spares.", "AMC", "resolved", "Annual Maintenance Contract"),
        ("Renew the AMC contract for repairs.", "AMC", "resolved", "Annual Maintenance Contract"),
        ("We watched an AMC movie.", "AMC", "unknown", "UNKNOWN"),
        ("The EMI test checks electro magnetic interference.", "EMI", "resolved", "Electro Magnetic Interference"),
        ("Pay the EMI instalment next month.", "EMI", "unknown", "UNKNOWN"),
        ("The loan EMI is due on Friday.", "EMI", "unknown", "UNKNOWN"),
        ("The committee defined Battle Damage Assessment (BDA) for this trial.", "BDA", "resolved", "Battle Damage Assessment"),
        ("Use Battle Damage Assessment (BDA) in the report.", "BDA", "resolved", "Battle Damage Assessment"),
        ("DGQA will lead the QA inspection.", "QA", "resolved", "Quality Assurance"),
        ("QA trial reports go to the quality cell.", "QA", "resolved", "Quality Assurance"),
        ("Fill the QA questionnaire before leaving.", "QA", "unknown", "UNKNOWN"),
        ("The equipment is supplied in a fully formed FF state.", "FF", "resolved", "Fully Formed"),
        ("The grade written on the card is FF.", "FF", "unknown", "UNKNOWN"),
        ("The CPU and the AoN reference are unrelated.", "CPU", "absent", None),
        ("Measure CPU load during the copy.", "CPU", "absent", None),
        ("See the PDF for the RFP annex.", "PDF", "absent", None),
        ("The RFI lists Operational Requirements OR for the ship.", "OR", "resolved", "Operational Requirements"),
        ("OR in this paragraph means the operational requirement.", "OR", "resolved", "Operational Requirements"),
        ("The ship or the boat will sail at dawn.", "OR", "absent", None),
        ("The development agency DA will build the prototype.", "DA", "resolved", "Development Agency"),
        ("Select one DA for prototype development.", "DA", "resolved", "Development Agency"),
        ("The district attorney, called DA, spoke to the press.", "DA", "unknown", "UNKNOWN"),
        ("The MoD acquisition wing issued the note.", "MOD", "resolved", "Ministry of Defence"),
        ("A MoD letter dated May is enclosed.", "MOD", "resolved", "Ministry of Defence"),
        ("The buy may use the G2G route.", "G2G", "resolved", "Government to Government"),
        ("An IGA can support the foreign purchase.", "IGA", "resolved", "Inter Government Agreement"),
    ]
    items = []
    for index, (text, key, status, meaning) in enumerate(rows, start=1):
        items.append(
            {
                "id": f"A{index:03d}",
                "text": text,
                "target": key,
                "expected_status": status,
                "expected_meaning": meaning,
            }
        )
    if len(items) != 100:
        raise SystemExit(f"Expected 100 acronym items, found {len(items)}")
    return items


def summary_items() -> list[dict]:
    """Synthetic passages. Facts are planted by this script, not copied from a government PDF."""
    equipment = [
        "HF radios", "night-vision goggles", "assault boats", "field kitchens",
        "radar simulators", "drone batteries", "bridge girders", "medical kits",
        "signal shelters", "water pumps",
    ]
    bodies = ["DAC", "DPB", "SPB", "SHQ"]
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October"]
    items = []
    for index in range(90):
        day = (index % 27) + 1
        month = months[index % 10]
        year = 2020 + (index % 6)
        qty = 12 + index
        cost = 15 + index
        delivery_year = year + 2
        item_name = equipment[index % 10]
        body = bodies[index % 4]
        text = (
            f"On {day} {month} {year}, the {body} accorded Acceptance of Necessity "
            f"for {qty} {item_name}. The estimated cost is Rs {cost} crore. "
            f"Delivery is planned for June {delivery_year}. "
            f"The vendor must provide a two-year warranty."
        )
        items.append(
            {
                "id": f"S{index + 1:03d}",
                "text": text,
                "page": 1,
                "required_facts": [str(day), month, str(year), str(qty), item_name, str(cost), str(delivery_year), "warranty"],
                "notes": "Synthetic passage written for evaluation. Not a government document.",
            }
        )
    vague = [
        "The committee discussed options and adjourned.",
        "Members exchanged views and agreed to meet again.",
        "A general briefing was held in the conference room.",
        "The folder contains miscellaneous correspondence.",
        "Participants reviewed the agenda without a decision.",
        "The working group requested more time.",
        "No figure, date, or quantity is stated in this note.",
        "The annex mentioned in the covering slip is not attached.",
        "Stakeholders will be consulted at a later stage.",
        "This page only records that the file was received.",
    ]
    for offset, text in enumerate(vague, start=91):
        items.append(
            {
                "id": f"S{offset:03d}",
                "text": text,
                "page": 1,
                "required_facts": [],
                "notes": "Low-information synthetic passage. A faithful summary should not invent facts.",
            }
        )
    if len(items) != 100:
        raise SystemExit(f"Expected 100 summary items, found {len(items)}")
    return items


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    acronym_path = OUT / "acronym_test.json"
    summary_path = OUT / "summary_test.json"
    acronym_path.write_text(
        json.dumps(
            {
                "description": "100 held-out acronym items. Labels were authored for this assignment and are not produced by the resolver.",
                "items": acronym_items(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    summary_path.write_text(
        json.dumps(
            {
                "description": "100 synthetic summary items. They are not training data. The model is not fine-tuned on them.",
                "items": summary_items(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {acronym_path}")
    print(f"Wrote {summary_path}")


if __name__ == "__main__":
    main()
