/**
 * PayMongo QRPH client — server-side only (uses PAYMONGO_SECRET_KEY).
 * Flow: create Payment Intent -> create a "qrph" Payment Method -> attach
 * the method to the intent (returns a QR image to display) -> poll the
 * intent until status is "succeeded".
 * https://docs.paymongo.com/docs/pipm-workflow
 */

const PAYMONGO_API_URL = "https://api.paymongo.com/v1";

function authHeader(): string {
  const secretKey = process.env.PAYMONGO_SECRET_KEY ?? "";
  return `Basic ${Buffer.from(`${secretKey}:`).toString("base64")}`;
}

async function paymongoRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${PAYMONGO_API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      Authorization: authHeader(),
      ...init?.headers,
    },
  });
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const message = body?.errors?.[0]?.detail ?? `PayMongo request failed (${res.status})`;
    throw new Error(message);
  }
  return body as T;
}

interface PaymongoResource<A> {
  data: { id: string; type: string; attributes: A };
}

interface PaymentIntentAttributes {
  amount: number;
  currency: string;
  status: string;
  client_key: string;
  payment_method_allowed: string[];
  next_action: {
    type: string;
    code?: { image_url?: string };
  } | null;
}

interface PaymentMethodAttributes {
  type: string;
}

export interface QrphBilling {
  name: string;
  email: string;
  phone?: string;
}

export interface QrphIntent {
  paymentIntentId: string;
  clientKey: string;
  status: string;
  qrImageUrl: string | null;
}

/**
 * Creates a Payment Intent, a QRPH Payment Method, and attaches them —
 * one round trip from the caller's perspective. `amountPhp` is whole pesos;
 * PayMongo amounts are centavos (₱20.00 -> 2000), per the API docs.
 */
export async function createQrphIntent(amountPhp: number, description: string, billing: QrphBilling): Promise<QrphIntent> {
  const intent = await paymongoRequest<PaymongoResource<PaymentIntentAttributes>>("/payment_intents", {
    method: "POST",
    body: JSON.stringify({
      data: {
        attributes: {
          amount: Math.round(amountPhp * 100),
          currency: "PHP",
          description,
          payment_method_allowed: ["qrph"],
          capture_type: "automatic",
        },
      },
    }),
  });

  const method = await paymongoRequest<PaymongoResource<PaymentMethodAttributes>>("/payment_methods", {
    method: "POST",
    body: JSON.stringify({
      data: {
        attributes: {
          type: "qrph",
          billing: {
            name: billing.name,
            email: billing.email,
            phone: billing.phone,
          },
        },
      },
    }),
  });

  const attached = await paymongoRequest<PaymongoResource<PaymentIntentAttributes>>(
    `/payment_intents/${intent.data.id}/attach`,
    {
      method: "POST",
      body: JSON.stringify({
        data: { attributes: { payment_method: method.data.id } },
      }),
    },
  );

  return {
    paymentIntentId: attached.data.id,
    clientKey: attached.data.attributes.client_key,
    status: attached.data.attributes.status,
    qrImageUrl: attached.data.attributes.next_action?.code?.image_url ?? null,
  };
}

export async function getPaymentIntentStatus(paymentIntentId: string): Promise<string> {
  const intent = await paymongoRequest<PaymongoResource<PaymentIntentAttributes>>(
    `/payment_intents/${paymentIntentId}`,
  );
  return intent.data.attributes.status;
}
