/**
 * PayPal Orders v2 client — server-side only, sandbox environment.
 * Flow: get an OAuth2 access token -> create an order (intent CAPTURE) ->
 * redirect buyer to the approval link -> capture on return.
 * https://developer.paypal.com/docs/api/orders/v2/
 */

const PAYPAL_API_URL = "https://api-m.sandbox.paypal.com";

async function getAccessToken(): Promise<string> {
  const clientId = process.env.PAYPAL_CLIENT_ID ?? "";
  const secret = process.env.PAYPAL_SECRET ?? "";
  const credentials = Buffer.from(`${clientId}:${secret}`).toString("base64");

  const res = await fetch(`${PAYPAL_API_URL}/v1/oauth2/token`, {
    method: "POST",
    headers: {
      Authorization: `Basic ${credentials}`,
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body: "grant_type=client_credentials",
  });
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(body?.error_description ?? `PayPal auth failed (${res.status})`);
  }
  return body.access_token as string;
}

async function paypalRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const accessToken = await getAccessToken();
  const res = await fetch(`${PAYPAL_API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${accessToken}`,
      Prefer: "return=representation",
      ...init?.headers,
    },
  });
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const message = body?.message ?? `PayPal request failed (${res.status})`;
    throw new Error(message);
  }
  return body as T;
}

interface PaypalLink {
  href: string;
  rel: string;
  method: string;
}

interface PaypalOrder {
  id: string;
  status: string;
  links: PaypalLink[];
}

export interface CreatedOrder {
  orderId: string;
  approveUrl: string | null;
}

export async function createOrder(amountPhp: number, description: string, returnUrl: string, cancelUrl: string): Promise<CreatedOrder> {
  const order = await paypalRequest<PaypalOrder>("/v2/checkout/orders", {
    method: "POST",
    body: JSON.stringify({
      intent: "CAPTURE",
      purchase_units: [
        {
          description,
          amount: { currency_code: "PHP", value: amountPhp.toFixed(2) },
        },
      ],
      application_context: {
        return_url: returnUrl,
        cancel_url: cancelUrl,
        user_action: "PAY_NOW",
      },
    }),
  });

  const approveUrl = order.links.find((link) => link.rel === "approve")?.href ?? null;
  return { orderId: order.id, approveUrl };
}

export interface CapturedOrder {
  orderId: string;
  status: string;
  captureId: string | null;
  amount: number | null;
}

export async function captureOrder(orderId: string): Promise<CapturedOrder> {
  const captured = await paypalRequest<{
    id: string;
    status: string;
    purchase_units: Array<{
      payments?: { captures?: Array<{ id: string; amount: { value: string } }> };
    }>;
  }>(`/v2/checkout/orders/${orderId}/capture`, { method: "POST", body: "{}" });

  const capture = captured.purchase_units[0]?.payments?.captures?.[0];
  return {
    orderId: captured.id,
    status: captured.status,
    captureId: capture?.id ?? null,
    amount: capture ? Number(capture.amount.value) : null,
  };
}
