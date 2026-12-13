from app.ocr.types import DocumentProfile, FieldDefinition, OcrConfig


DATE_CONFIG = OcrConfig(
    psm=7,
    whitelist="0123456789/-.",
)
IDENTIFIER_CONFIG = OcrConfig(
    psm=7,
    whitelist="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-/",
)
GENERAL_CONFIG = OcrConfig(psm=7)
BLOCK_CONFIG = OcrConfig(psm=6)


def _field(
    code: str,
    aliases: tuple[str, ...],
    kind: str,
    *,
    required: bool = False,
    primary: OcrConfig = GENERAL_CONFIG,
    fallback: OcrConfig | None = None,
    region_mode: str = "right_of_label",
) -> FieldDefinition:
    return FieldDefinition(
        code=code,
        label_aliases=aliases,
        kind=kind,
        required=required,
        primary_config=primary,
        fallback_config=fallback,
        region_mode=region_mode,
    )


DRIVER_LICENSE = DocumentProfile(
    code="driver_license",
    category="driver_license",
    fields=(
        _field(
            "licence_number",
            ("licence number", "license number", "dl number"),
            "identifier",
            required=True,
            primary=IDENTIFIER_CONFIG,
        ),
        _field(
            "full_name",
            ("full name", "surname and names", "holder name"),
            "general_text",
            required=True,
            primary=GENERAL_CONFIG,
        ),
        _field(
            "date_of_birth",
            ("date of birth", "birth date", "dob"),
            "date",
            primary=DATE_CONFIG,
        ),
        _field(
            "issue_date",
            ("issue date", "date issued", "issued"),
            "date",
            primary=DATE_CONFIG,
        ),
        _field(
            "expiry_date",
            ("expiry date", "expires", "valid until"),
            "date",
            primary=DATE_CONFIG,
        ),
        _field(
            "licence_categories",
            ("licence categories", "license categories", "categories"),
            "general_text",
            primary=BLOCK_CONFIG,
            region_mode="below_label",
        ),
    ),
)


VEHICLE_LICENSE_DISC = DocumentProfile(
    code="vehicle_license_disc",
    category="vehicle_license_disc",
    fields=(
        _field(
            "registration_number",
            ("registration number", "registration no", "registration"),
            "identifier",
            required=True,
            primary=IDENTIFIER_CONFIG,
        ),
        _field(
            "vin_chassis_number",
            ("vin", "chassis number", "chassis no"),
            "identifier",
            primary=IDENTIFIER_CONFIG,
        ),
        _field(
            "vehicle_make",
            ("vehicle make", "make"),
            "general_text",
            primary=GENERAL_CONFIG,
        ),
        _field(
            "vehicle_model",
            ("vehicle model", "model"),
            "general_text",
            primary=GENERAL_CONFIG,
        ),
        _field(
            "owner_information",
            ("owner", "owner name", "registered owner"),
            "general_text",
            primary=GENERAL_CONFIG,
        ),
        _field(
            "tare",
            ("tare", "tare weight"),
            "numeric",
            primary=OcrConfig(psm=7, whitelist="0123456789.,"),
        ),
        _field(
            "validity_information",
            ("validity", "valid until", "expiry date", "expires"),
            "date",
            primary=DATE_CONFIG,
        ),
    ),
)


PERMIT_FIELDS = (
    _field(
        "permit_number",
        ("permit number", "permit no", "permit"),
        "identifier",
        required=True,
        primary=IDENTIFIER_CONFIG,
        fallback=OcrConfig(psm=11),
    ),
    _field(
        "permit_class",
        ("permit class", "class", "b-permit", "permit"),
        "identifier",
        required=True,
        primary=OcrConfig(psm=6, whitelist="ABCDabcd"),
        fallback=OcrConfig(psm=10, whitelist="ABCDabcd"),
        region_mode="label",
    ),
    _field(
        "holder_operator",
        ("holder", "operator", "holder/operator"),
        "general_text",
        primary=GENERAL_CONFIG,
        region_mode="below_label",
    ),
    _field(
        "vehicle_registration",
        ("vehicle registration", "registration", "registration no"),
        "identifier",
        primary=IDENTIFIER_CONFIG,
    ),
    _field(
        "issue_date",
        ("issue date", "date issued", "issued"),
        "date",
        primary=DATE_CONFIG,
    ),
    _field(
        "expiry_date",
        ("expiry date", "expires", "valid until"),
        "date",
        primary=DATE_CONFIG,
    ),
)


PUBLIC_TRANSPORT_PERMIT_A = DocumentProfile(
    code="public_transport_permit_a",
    category="public_transport_permit",
    fields=PERMIT_FIELDS,
)
PUBLIC_TRANSPORT_PERMIT_B = DocumentProfile(
    code="public_transport_permit_b",
    category="public_transport_permit",
    fields=PERMIT_FIELDS,
)
PUBLIC_TRANSPORT_PERMIT_C = DocumentProfile(
    code="public_transport_permit_c",
    category="public_transport_permit",
    fields=PERMIT_FIELDS,
)
PUBLIC_TRANSPORT_PERMIT_D = DocumentProfile(
    code="public_transport_permit_d",
    category="public_transport_permit",
    fields=PERMIT_FIELDS,
)


PROFILES = {
    profile.code: profile
    for profile in (
        DRIVER_LICENSE,
        VEHICLE_LICENSE_DISC,
        PUBLIC_TRANSPORT_PERMIT_A,
        PUBLIC_TRANSPORT_PERMIT_B,
        PUBLIC_TRANSPORT_PERMIT_C,
        PUBLIC_TRANSPORT_PERMIT_D,
    )
}


def get_profile(document_type_code: str) -> DocumentProfile:
    try:
        return PROFILES[document_type_code]
    except KeyError:
        raise ValueError(
            f"Unsupported document type: {document_type_code}",
        ) from None
