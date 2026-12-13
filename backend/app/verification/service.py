class VerificationNotImplementedError(RuntimeError):
    pass


class VerificationService:
    def evaluate(self, extracted_fields: object) -> object:
        del extracted_fields
        raise VerificationNotImplementedError(
            "Verification rules are not implemented in the backend foundation.",
        )

