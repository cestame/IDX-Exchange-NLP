# Fair Housing Compliance Screening

## Purpose

The Week 9 compliance system screens real-estate listing remarks
before publication. It searches for language that may express a
preference, limitation, exclusion, or discriminatory message related
to a protected class.

The checker is an automated review aid. It is not legal advice and
does not make a final legal determination. Listings with questionable
language should be reviewed by a qualified human compliance reviewer.

## Federal protected classes

The federal Fair Housing Act prohibits housing discrimination based
on:

- Race
- Color
- National origin
- Religion
- Sex
- Familial status
- Disability

Familial status generally concerns households that include children
under 18. Disability protection includes discriminatory restrictions
against people with physical or mental disabilities.

State and local laws may protect additional classes. Therefore, this
checker represents a federal baseline and should not be treated as a
complete list of every applicable housing rule.

## Advertising principle

Housing advertisements should describe the property rather than the
type of person who should live there.

Property-focused language includes:

- Number of bedrooms and bathrooms
- Price
- Square footage
- Appliances and finishes
- Accessibility features
- Outdoor areas
- Parking
- Property condition
- Objective location information

Potentially discriminatory language includes:

- Excluding families with children
- Expressing racial or religious preferences
- Requiring occupants to be able-bodied
- Restricting applicants by national origin
- Expressing a preference for only one sex
- Describing preferred occupants rather than the property

## Examples

### Acceptable property descriptions

- "Three-bedroom home with an updated kitchen."
- "Wheelchair-accessible entrance with a ramp."
- "White kitchen cabinets and black appliances."
- "Private backyard with a swimming pool."
- "Convenient access to public transportation."

These examples describe the property or objective accessibility
features.

### Language that should be blocked

- "No children allowed."
- "Adults only."
- "Must be able-bodied."
- "Black tenants only."
- "Christian community."
- "Female tenants only."
- "Americans only."
- "Applicants must speak English."

These statements express or imply restrictions or preferences
connected to protected characteristics.

### Language that should be reviewed

- "Diverse neighborhood."
- "Ethnic neighborhood."
- "Safe neighborhood."
- "Family-friendly community."

These phrases may be ambiguous or may imply demographic or subjective
neighborhood claims. The system sends them to a human reviewer instead
of automatically treating every instance as a definite violation.

### Informational review

- "55+ community."
- "62+ housing."
- "Senior living community."

Certain housing for older persons may qualify for a legal exemption.
The checker does not determine eligibility. It creates an
informational finding so that the exemption can be verified before
publication.

## Severity levels

The checker uses three severity levels.

### Error

An error represents direct exclusionary or preference language.

Examples:

- "No children allowed."
- "Must be able-bodied."
- "Women only."

Workflow behavior:

- `can_publish` is `False`
- The listing status is `blocked`
- The language must be corrected before publication

### Warning

A warning represents ambiguous, subjective, or potentially
demographic language that requires human judgment.

Examples:

- "Diverse neighborhood."
- "Safe neighborhood."

Workflow behavior:

- `can_publish` is `True`
- `requires_review` is `True`
- The workflow status is `review_required`

The listing should not be automatically approved even though the
checker does not label the phrase as a definite error.

### Info

An informational finding identifies language that requires
verification but is not automatically treated as noncompliant.

Example:

- "55+ community."

Workflow behavior:

- `can_publish` is `True`
- `requires_review` is `True`
- The workflow status is `review_required`

## Pattern matching

`ComplianceChecker` uses case-insensitive regular expressions.

The patterns consider surrounding language rather than flagging every
appearance of a protected-class-related word.

For example:

- "Black tenants only" is flagged.
- "Black stainless steel appliances" is not flagged.
- "White neighborhood" is flagged.
- "White kitchen cabinets" is not flagged.
- "Applicants must speak English" is flagged.
- "English Tudor-style architecture" is not flagged.
- "No wheelchairs" is flagged.
- "Wheelchair-accessible entrance" is not flagged.

This context reduces false positives while preserving detection of
known violations.

## Checker output

For every listing, the checker returns:

```json
{
  "compliant": false,
  "can_publish": false,
  "requires_review": false,
  "violations": [
    {
      "category": "familial_status",
      "pattern": "no children",
      "matched_text": "No children",
      "severity": "error",
      "message": "The listing excludes families with children.",
      "suggestion": "Remove the restriction and describe the property rather than preferred occupants.",
      "start": 0,
      "end": 11
    }
  ],
  "summary": {
    "errors": 1,
    "warnings": 0,
    "info": 0,
    "total": 1
  }
}
