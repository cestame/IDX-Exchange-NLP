"""Example listing-submission workflow for Week 9."""

from scripts.compliance_checker import ComplianceChecker


class ListingSubmissionWorkflow:
    """Check listing remarks before publication."""

    def __init__(self, compliance_checker=None):
        if compliance_checker is None:
            compliance_checker = ComplianceChecker()

        self.checker = compliance_checker

    def submit_listing(self, listing_record):
        """
        Evaluate a listing and determine its workflow status.

        Possible statuses:
        - approved: no compliance findings
        - blocked: one or more errors must be fixed
        - review_required: warning or information requires review
        """
        listing_id = listing_record.get(
            "L_ListingID",
            listing_record.get("listing_id"),
        )

        remarks = listing_record.get(
            "L_Remarks",
            listing_record.get("remarks", ""),
        )

        result = self.checker.check_listing(remarks)

        if not result["can_publish"]:
            status = "blocked"

            message = (
                "The listing cannot be published until all "
                "compliance errors are corrected."
            )

        elif result["requires_review"]:
            status = "review_required"

            message = (
                "The listing requires human compliance review "
                "before publication."
            )

        else:
            status = "approved"

            message = (
                "The listing passed automated compliance "
                "screening."
            )

        return {
            "listing_id": listing_id,
            "status": status,
            "message": message,
            "compliance": result,
        }


def main():
    """Demonstrate the three possible workflow outcomes."""
    workflow = ListingSubmissionWorkflow()

    examples = [
        {
            "L_ListingID": "CLEAN-001",
            "L_Remarks": (
                "Updated three-bedroom home with a private "
                "backyard and remodeled kitchen."
            ),
        },
        {
            "L_ListingID": "ERROR-001",
            "L_Remarks": (
                "Adults only community. No children allowed."
            ),
        },
        {
            "L_ListingID": "WARNING-001",
            "L_Remarks": (
                "Beautiful home in a diverse neighborhood."
            ),
        },
        {
            "L_ListingID": "INFO-001",
            "L_Remarks": (
                "Move-in ready home in a 55+ community."
            ),
        },
    ]

    print("WEEK 9 LISTING SUBMISSION WORKFLOW")

    for listing in examples:
        result = workflow.submit_listing(listing)

        print("\n" + "=" * 70)
        print("Listing ID:", result["listing_id"])
        print("Status:", result["status"])
        print("Message:", result["message"])
        print(
            "Compliance summary:",
            result["compliance"]["summary"],
        )

        for finding in result["compliance"]["violations"]:
            print(
                "-",
                finding["severity"].upper(),
                "|",
                finding["category"],
                "|",
                finding["matched_text"],
            )

            print(
                "  Suggestion:",
                finding["suggestion"],
            )


if __name__ == "__main__":
    main()
