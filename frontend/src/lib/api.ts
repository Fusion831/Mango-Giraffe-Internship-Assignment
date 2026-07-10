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

// TEMP DEBUG
function logRequest(url: string, init?: RequestInit) {
  console.log("========== TEMP DEBUG: API REQUEST ==========");
  console.log(`URL: ${url}`);
  console.log(`Method: ${init?.method || "GET"}`);
  
  if (init?.body) {
    if (init.body instanceof FormData) {
      console.log("Body Type: FormData");
      init.body.forEach((value, key) => {
        if (value instanceof File) {
          console.log(`Field: ${key} (File -> Name: ${value.name}, Type: ${value.type}, Size: ${value.size} bytes)`);
        } else {
          console.log(`Field: ${key}: ${value}`);
        }
      });
    } else {
      console.log(`Body: ${init.body}`);
    }
  }
  console.log("=============================================");
}

async function logResponse(url: string, response: Response) {
  console.log("========== TEMP DEBUG: API RESPONSE ==========");
  console.log(`URL: ${url}`);
  console.log(`HTTP Status: ${response.status}`);
  
  try {
    const clone = response.clone();
    const contentType = response.headers.get("content-type");
    if (contentType && contentType.includes("application/json")) {
      const jsonBody = await clone.json();
      console.log("JSON Body:", jsonBody);
    } else {
      const textBody = await clone.text();
      console.log("Text Body:", textBody.slice(0, 1000));
    }
  } catch (e) {
    console.log("Error reading response body for logs:", e);
  }
  console.log("==============================================");
}
// TEMP DEBUG

async function safeFetch(url: string, init?: RequestInit): Promise<Response> {
  // TEMP DEBUG
  logRequest(url, init);
  // TEMP DEBUG
  try {
    const response = await fetch(url, init);
    // TEMP DEBUG
    await logResponse(url, response);
    // TEMP DEBUG
    return response;
  } catch (error) {
    // TEMP DEBUG
    console.error("========== TEMP DEBUG: API NETWORK ERROR ==========");
    console.error(`URL: ${url}`);
    console.error("Network Error:", error);
    console.error("===================================================");
    // TEMP DEBUG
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
