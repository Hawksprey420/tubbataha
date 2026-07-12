/**
 * Detects whether PayMongo / PayPal sandbox credentials have been swapped in
 * for the placeholder values shipped in `.env.example`. Mirrors the
 * `'placeholder' in settings.CLERK_SECRET_KEY` check in Tandikan's
 * `apps/core/authentication.py`.
 */

function isPlaceholder(value: string | undefined): boolean {
  if (!value) return true;
  return value.includes("your-") || value.includes("placeholder");
}

export function isPaymongoConfigured(): boolean {
  return !isPlaceholder(process.env.PAYMONGO_SECRET_KEY);
}

export function isPaypalConfigured(): boolean {
  return !isPlaceholder(process.env.PAYPAL_CLIENT_ID) && !isPlaceholder(process.env.PAYPAL_SECRET);
}
