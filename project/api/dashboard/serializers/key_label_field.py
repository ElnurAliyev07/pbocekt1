from rest_framework import serializers

class KeyLabelField(serializers.Field):
    def __init__(self, choices_field, **kwargs):
        super().__init__(**kwargs)
        self.choices_field = choices_field

    def to_representation(self, obj):
        if hasattr(obj, self.choices_field):
            field_value = getattr(obj, self.choices_field)
            return {
                "key": field_value,
                "label": getattr(obj, f"get_{self.choices_field}_display")(),
            }
        return None