import hashlib

def generate_signature_hash(quotation):
    raw = f"{quotation.quotation_no}|{quotation.date}|{quotation.internal_pic_id}"
    return hashlib.sha256(raw.encode()).hexdigest()
