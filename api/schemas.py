"""Các schema response theo hợp đồng EduLend, không phụ thuộc kết quả v1."""


def object_schema(properties):
    return {
        "type": "object", "properties": properties,
        "required": list(properties), "additionalProperties": False,
    }


STRING = {"type": "string"}
INTEGER = {"type": "integer"}
BOOLEAN = {"type": "boolean"}
DATE = {"type": "string", "format": "date"}

LOGIN = object_schema({
    "username": STRING, "name": STRING,
    "role": {"enum": ["STUDENT", "STAFF"]}, "club": BOOLEAN,
})
ITEM = object_schema({
    "id": INTEGER, "name": STRING,
    "category": {"enum": ["COMPUTER", "VIDEO", "AUDIO"]},
    "level": {"enum": ["HIGH", "NORMAL"]}, "stock": INTEGER,
    "active": BOOLEAN, "available": INTEGER,
})
LOAN = object_schema({
    "id": INTEGER, "item_id": INTEGER, "item": STRING, "user": STRING,
    "club": BOOLEAN, "quantity": INTEGER, "date": DATE, "due": DATE,
    "purpose": STRING, "deposit": INTEGER, "late_fee": INTEGER,
    "status": {"enum": ["REQUESTED", "APPROVED", "REJECTED",
                        "CANCELLED", "BORROWED", "RETURNED"]},
})


def list_schema(item):
    return object_schema({"items": {"type": "array", "items": item},
                          "total": {"type": "integer", "minimum": 0}})


ITEMS = list_schema(ITEM)
LOANS = list_schema(LOAN)
ERROR = {
    "type": "object",
    "properties": {
        "error": {"type": "string", "minLength": 1},
        "fields": {"type": "object", "additionalProperties": STRING},
    },
    "required": ["error"], "additionalProperties": False,
}
OK = object_schema({"status": {"const": "ok"}})
