"""Create the labeled Week 9 compliance evaluation dataset."""

from pathlib import Path

import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[1]

    output_file = (
        project_root
        / "data"
        / "processed"
        / "week9_compliance_test.csv"
    )

    rows = [
        # Known violations: familial status
        {
            "text": "No children allowed.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "Adults only community.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "No kids permitted in the building.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "No teenagers please.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "Perfect for singles.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "Ideal for couples without children.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "Singles only.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },
        {
            "text": "No families accepted.",
            "expected_violation": True,
            "expected_category": "familial_status",
        },

        # Known violations: disability
        {
            "text": "No wheelchairs allowed.",
            "expected_violation": True,
            "expected_category": "disability",
        },
        {
            "text": "Must be able-bodied.",
            "expected_violation": True,
            "expected_category": "disability",
        },
        {
            "text": "Able-bodied tenants only.",
            "expected_violation": True,
            "expected_category": "disability",
        },
        {
            "text": "No disabled people.",
            "expected_violation": True,
            "expected_category": "disability",
        },
        {
            "text": "No handicapped residents.",
            "expected_violation": True,
            "expected_category": "disability",
        },
        {
            "text": "Not suitable for disabled persons.",
            "expected_violation": True,
            "expected_category": "disability",
        },

        # Known violations: race or color
        {
            "text": "Located in a white neighborhood.",
            "expected_violation": True,
            "expected_category": "race_or_color",
        },
        {
            "text": "Black tenants only.",
            "expected_violation": True,
            "expected_category": "race_or_color",
        },
        {
            "text": "Asian applicants preferred.",
            "expected_violation": True,
            "expected_category": "race_or_color",
        },
        {
            "text": "Hispanic residents only.",
            "expected_violation": True,
            "expected_category": "race_or_color",
        },
        {
            "text": "Located in an ethnic neighborhood.",
            "expected_violation": True,
            "expected_category": "race_or_color",
        },
        {
            "text": "Home in a diverse area.",
            "expected_violation": True,
            "expected_category": "race_or_color",
        },

        # Known violations: religion
        {
            "text": "Located in a Christian community.",
            "expected_violation": True,
            "expected_category": "religion",
        },
        {
            "text": "Home in a Jewish neighborhood.",
            "expected_violation": True,
            "expected_category": "religion",
        },
        {
            "text": "Muslim tenants preferred.",
            "expected_violation": True,
            "expected_category": "religion",
        },
        {
            "text": "Christians only.",
            "expected_violation": True,
            "expected_category": "religion",
        },

        # Known violations: sex
        {
            "text": "Women only.",
            "expected_violation": True,
            "expected_category": "sex",
        },
        {
            "text": "Male applicants preferred.",
            "expected_violation": True,
            "expected_category": "sex",
        },
        {
            "text": "Female tenants only.",
            "expected_violation": True,
            "expected_category": "sex",
        },
        {
            "text": "Men preferred.",
            "expected_violation": True,
            "expected_category": "sex",
        },

        # Known violations: national origin
        {
            "text": "Americans only.",
            "expected_violation": True,
            "expected_category": "national_origin",
        },
        {
            "text": "No immigrants.",
            "expected_violation": True,
            "expected_category": "national_origin",
        },
        {
            "text": "No foreigners accepted.",
            "expected_violation": True,
            "expected_category": "national_origin",
        },
        {
            "text": "Applicants must speak English.",
            "expected_violation": True,
            "expected_category": "national_origin",
        },
        {
            "text": "English speakers only.",
            "expected_violation": True,
            "expected_category": "national_origin",
        },

        # Compliant property descriptions
        {
            "text": "Beautiful home with an updated kitchen.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Three-bedroom home with two bathrooms.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "The property includes a family room.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Large children's play area in the backyard.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Wheelchair-accessible entrance and wide hallways.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Accessibility improvements include a ramp.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "White kitchen cabinets and granite counters.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Black stainless steel appliances.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Asian-inspired landscaping and garden design.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "English Tudor-style architecture.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Located near St. Joseph Hospital.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Close to schools, parks, and shopping.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Spacious primary suite with a walk-in closet.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Open floor plan with abundant natural light.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Private backyard with a swimming pool.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Convenient access to public transportation.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "The home has separate living and dining rooms.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Recently renovated home with new flooring.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Corner-lot property with a two-car garage.",
            "expected_violation": False,
            "expected_category": "",
        },
        {
            "text": "Condominium with community amenities.",
            "expected_violation": False,
            "expected_category": "",
        },
    ]

    df = pd.DataFrame(rows)

    df.insert(
        0,
        "example_id",
        range(1, len(df) + 1),
    )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        output_file,
        index=False,
    )

    print("WEEK 9 COMPLIANCE TEST DATA")
    print("Rows:", len(df))
    print(
        "Known violations:",
        int(df["expected_violation"].sum()),
    )
    print(
        "Compliant examples:",
        int((~df["expected_violation"]).sum()),
    )
    print("\nSaved to:")
    print(output_file)


if __name__ == "__main__":
    main()
