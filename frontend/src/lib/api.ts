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

  const response = await fetch(`${API_BASE_URL}/api/upload-contract`, {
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
  const response = await fetch(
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
  const response = await fetch(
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
