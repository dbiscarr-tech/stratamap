// Fictitious web application of the library example.
import { signIn } from "./login";

const API_URL = process.env.API_URL;

export async function searchBooks(text: string) {
  const answer = await fetch(`${API_URL}/books?q=${encodeURIComponent(text)}`);
  return answer.json();
}

export async function requestLoan(bookId: number) {
  const token = await signIn();
  return fetch(`${API_URL}/loans`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify({ book_id: bookId }),
  });
}

export async function recordReturn(loanId: number) {
  const token = await signIn();
  return fetch(`${API_URL}/admin/returns/${loanId}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
  });
}
