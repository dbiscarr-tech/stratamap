// Sign-in against an external identity provider. Its address comes from the environment.
const OIDC_URL = process.env.OIDC_URL;

export async function signIn(): Promise<string> {
  const answer = await fetch(`${OIDC_URL}/token`, { method: "POST" });
  return (await answer.json()).access_token;
}
