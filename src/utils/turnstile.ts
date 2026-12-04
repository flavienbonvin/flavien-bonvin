const verifyUrl = "https://challenges.cloudflare.com/turnstile/v0/siteverify";

type TurnstileResponse = { success: boolean; "error-codes"?: string[] };

/** Validates a Turnstile token server-side. Fails closed on any error. */
export async function verifyTurnstile(
    token: string,
    secret: string | undefined,
    ip?: string | null,
): Promise<boolean> {
    if (!secret || !token) return false;

    const body = new FormData();
    body.append("secret", secret);
    body.append("response", token);
    if (ip) body.append("remoteip", ip);

    try {
        const res = await fetch(verifyUrl, { method: "POST", body });
        if (!res.ok) return false;
        const data = (await res.json()) as TurnstileResponse;
        return data.success === true;
    } catch {
        return false;
    }
}
