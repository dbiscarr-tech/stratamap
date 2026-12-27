"""HTTP operations of the library."""
from flask import Blueprint, request

from api import auth, data

bp = Blueprint("library", __name__)


@bp.get("/books")
def search_books():
    return data.find_books(request.args.get("q", ""))


@bp.post("/loans")
def request_loan():
    reader_id = auth.current_user()
    return data.create_loan(reader_id, request.json["book_id"])


@bp.post("/admin/returns/<int:loan_id>")
def record_return(loan_id):
    auth.current_user()
    data.close_loan(loan_id)
    return "", 204
