export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export interface UploadContractResponse {
  id: string;
  document_id: string;
  signature_request_id: string;
  status: string;
  signer_url: string | null;
}

export interface SignatureStatusResponse {
  signatureRequestId: string;
  documentId: string;
  status: string;
  signerStatus: string;
  signerUrl: string | null;
  signedAt: string | null;
}

async function safeFetch(url: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(url, init);
  } catch (error) {
    throw new Error("Unable to connect to the backend server. Please check your internet connection or try again later.");
  }
}

export function getFriendlyErrorMessage(error: any): string {
  const msg = (error?.message || String(error)).toLowerCase();

  // 1. Connection / Network level failures
  if (msg.includes("fetch") || msg.includes("network") || msg.includes("unable to connect") || msg.includes("connect to the backend")) {
    return "Unable to connect to the backend server. Please check your internet connection or try again later.";
  }

  // 2. Setu Client / credentials / Sandbox-Production / Onboarding & KYC failures (403, 401, Forbidden, Unauthorized, etc.)
  if (msg.includes("403") || msg.includes("forbidden") || msg.includes("unauthorized") || msg.includes("credential") || msg.includes("setu client") || msg.includes("client id") || msg.includes("secret") || msg.includes("product instance")) {
    return "eSign ability currently not available. Please verify credentials or try again later.";
  }

  // 3. General Setu failures
  if (msg.includes("setu") || msg.includes("esign") || msg.includes("signature session") || msg.includes("document upload")) {
    return "eSign ability currently not available. Please try again later.";
  }

  // 4. Database / SQL / ORM / Connection Pool failures
  if (msg.includes("database") || msg.includes("postgres") || msg.includes("connection") || msg.includes("db") || msg.includes("pool")) {
    return "Database error. The request could not be processed. Please try again later.";
  }

  // 5. Not found cases
  if (msg.includes("not found")) {
    return "Signature request not found. Please check the ID and try again.";
  }

  return error?.message || "An unexpected error occurred. Please try again later.";
}

export async function uploadContract(
  file: File,
  signerIdentifier: string,
  signerDisplayName: string
): Promise<UploadContractResponse> {
  const formData = new FormData();
  formData.append("document", file);
  formData.append("signer_identifier", signerIdentifier);
  formData.append("signer_display_name", signerDisplayName);
  formData.append("redirect_url", `${window.location.origin}/status`);

  const response = await safeFetch(`${API_BASE_URL}/api/upload-contract`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Failed to upload contract.");
  }

  return response.json();
}

export async function getSignatureStatus(
  signatureRequestId: string
): Promise<SignatureStatusResponse> {
  const response = await safeFetch(
    `${API_BASE_URL}/api/signature-status/${signatureRequestId}`
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Failed to retrieve status.");
  }

  return response.json();
}

export async function downloadContract(
  signatureRequestId: string
): Promise<Blob> {
  const response = await safeFetch(
    `${API_BASE_URL}/api/download/${signatureRequestId}`
  );

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(
      errorData.detail || "Failed to download signed document."
    );
  }

  return response.blob();
}
