import asyncio
import sys

# Set selector event loop policy for Windows compatibility with psycopg async mode
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from app.clients.setu import SetuClient, SetuClientError
from app.schemas.setu import CreateSignatureRequest, SignatureConfig, SignerRequest

# A minimal valid PDF structure to test the Setu API upload
MINIMAL_PDF = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << >> /MediaBox [0 0 612 792] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 51 >>
stream
q
BT
/F1 12 Tf
72 712 Td
(Hello World) Tj
ET
Q
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000056 00000 n 
0000000111 00000 n 
0000000212 00000 n 
trailer
<< /Size 5 /Root 1 0 R >>
startxref
313
%%EOF
"""


async def main():
    print("Initializing SetuClient...")
    client = SetuClient()
    try:
        print("\n--- 1. Testing upload_document ---")
        try:
            upload_resp = await client.upload_document(
                document=MINIMAL_PDF, name="test-contract"
            )
            print("Upload successful!")
            print(f"Document ID: {upload_resp.id}")
            print(f"Expiry: {upload_resp.validUpto}")
            print(f"Trace ID: {upload_resp.traceId}")
        except SetuClientError as e:
            print(f"Upload failed: {e}")
            print(f"Response: {e.response_body}")
            return

        
        print("\n--- 2. Testing create_signature ---")
        signer = SignerRequest(
            identifier="9876543210",
            displayName="Ian Fernandes",
            signature=SignatureConfig(
                height=60, width=180, position="bottom-left", onPages=["1"]
            ),
        )
        request_data = CreateSignatureRequest(
            documentId=upload_resp.id,
            redirectUrl="https://example.com/callback",
            signers=[signer],
        )

        try:
            sig_resp = await client.create_signature(request_data)
            print("Signature request created successfully!")
            print(f"Signature Request ID: {sig_resp.id}")
            print(f"Status: {sig_resp.status}")
            print(f"Signer URL: {sig_resp.signers[0].url}")
            print(f"Trace ID: {sig_resp.traceId}")
        except SetuClientError as e:
            print(f"Signature creation failed: {e}")
            print(f"Response: {e.response_body}")
            return

        
        print("\n--- 3. Testing get_signature_status ---")
        try:
            status_resp = await client.get_signature_status(sig_resp.id)
            print("Get status successful!")
            print(f"Overall Status: {status_resp.status}")
            print(f"Signer Status: {status_resp.signers[0].status}")
        except SetuClientError as e:
            print(f"Status check failed: {e}")
            print(f"Response: {e.response_body}")
            return
        print("\n--- 4. Testing get_download_url ---")
        try:
            download_resp = await client.get_download_url(sig_resp.id)
            print("Download URL retrieved successfully (unexpected for unsigned doc!):")
            print(f"Download URL: {download_resp.downloadUrl}")
        except SetuClientError as e:
            print("Download URL retrieval failed (Expected behavior for unsigned doc):")
            print(f"Error Message: {e}")
            print(f"Response: {e.response_body}")
    finally:
        await client.client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
