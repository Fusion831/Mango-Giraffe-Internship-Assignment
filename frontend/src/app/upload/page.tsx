"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Navbar } from "@/components/Navbar";
import { FileUpload } from "@/components/FileUpload";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { useToast } from "@/components/Toast";
import { uploadContract } from "@/lib/api";
import { CheckCircle, Copy, Check } from "@phosphor-icons/react";
import { motion, AnimatePresence } from "framer-motion";

export default function UploadPage() {
  const router = useRouter();
  const { showToast } = useToast();

  // Form fields
  const [file, setFile] = useState<File | null>(null);
  const [phone, setPhone] = useState("9876543210");
  const [displayName, setDisplayName] = useState("Ian Fernandes");

  // Form states
  const [loading, setLoading] = useState(false);
  const [successFlash, setSuccessFlash] = useState(false);
  const [successData, setSuccessData] = useState<any | null>(null);

  // Field errors
  const [fileError, setFileError] = useState<string | null>(null);
  const [phoneError, setPhoneError] = useState<string | null>(null);
  const [nameError, setNameError] = useState<string | null>(null);

  // Clipboard copy state
  const [copied, setCopied] = useState(false);

  const handlePhoneChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = e.target.value;
    setPhone(val);
    if (phoneError) setPhoneError(null);
  };

  const handleNameChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = e.target.value;
    setDisplayName(val);
    if (nameError) setNameError(null);
  };

  const handleFileSelect = (selectedFile: File) => {
    setFile(selectedFile);
    setFileError(null);
  };

  const handleFileClear = () => {
    setFile(null);
    setFileError(null);
  };

  const validateForm = (): boolean => {
    let isValid = true;

    if (!file) {
      setFileError("PDF contract file is required.");
      isValid = false;
    }

    if (!phone.trim()) {
      setPhoneError("Phone number is required.");
      isValid = false;
    } else if (!/^\d{10}$/.test(phone.trim())) {
      setPhoneError("Phone number must be exactly 10 digits.");
      isValid = false;
    }

    if (!displayName.trim()) {
      setNameError("Display name is required.");
      isValid = false;
    } else if (displayName.trim().length < 3) {
      setNameError("Display name must be at least 3 characters.");
      isValid = false;
    }

    return isValid;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) return;

    setLoading(true);
    try {
      const data = await uploadContract(file!, phone, displayName);
      
      // Save to localStorage for recent requests list
      try {
        const recent = JSON.parse(localStorage.getItem("recent_requests") || "[]");
        const newItem = {
          id: data.signature_request_id,
          name: displayName,
          status: data.status,
          timestamp: new Date().toISOString(),
        };
        const updated = [newItem, ...recent.filter((r: any) => r.id !== data.signature_request_id)].slice(0, 6);
        localStorage.setItem("recent_requests", JSON.stringify(updated));
      } catch (e) {
        console.error("Failed to save to localStorage", e);
      }

      setSuccessFlash(true);
      setSuccessData(data);
    } catch (err: any) {
      showToast("error", "Upload Failed", err.message || "An unexpected error occurred.");
      setLoading(false);
    }
  };

  const handleCopy = () => {
    if (!successData) return;
    navigator.clipboard.writeText(successData.signature_request_id);
    setCopied(true);
    showToast("success", "Copied to clipboard");
    setTimeout(() => setCopied(false), 2000);
  };

  const handleSendAnother = () => {
    setFile(null);
    setSuccessFlash(false);
    setSuccessData(null);
    setLoading(false);
  };

  // Redirect effect on successData
  useEffect(() => {
    if (!successData) return;
    const timer = setTimeout(() => {
      router.push(`/status?signature_request_id=${successData.signature_request_id}`);
    }, 4000);
    return () => clearTimeout(timer);
  }, [successData, router]);

  // Framer variants for staggered entrance
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.08,
      },
    },
  };

  const itemVariants = {
    hidden: { y: 8, opacity: 0 },
    visible: {
      y: 0,
      opacity: 1,
      transition: { duration: 0.3, ease: "easeOut" as const },
    },
  };

  return (
    <>
      <Navbar />
      
      <div className="flex-1 flex flex-col justify-between pt-24 min-h-[calc(100vh-64px)]">
        <main className="flex-1 bg-[#FAFAF8] pb-12 px-4 sm:px-6 lg:px-8 flex items-center justify-center animate-fade-in">
          <div className="w-full max-w-[560px]">
            
            <div 
              className={`bg-white border rounded-xl shadow-[0_1px_2px_rgba(0,0,0,0.04),0_4px_8px_rgba(0,0,0,0.02)] p-6 sm:p-8 space-y-6 transition-all duration-300 ${
                successFlash ? "border-[#2D6A4F] ring-4 ring-[#E8F5E9]" : "border-[#E8E8E6]"
              }`}
            >
              <AnimatePresence mode="wait">
                {successData ? (
                  /* Enhancement 2: Inline Success State */
                  <motion.div
                    key="success"
                    variants={containerVariants}
                    initial="hidden"
                    animate="visible"
                    className="space-y-6"
                  >
                    {/* Success banner */}
                    <motion.div
                      variants={itemVariants}
                      className="flex items-start gap-4 bg-[#F5FBF7] border border-[#E8E8E6] border-l-[3px] border-l-[#2D6A4F] rounded-lg p-4 sm:p-5"
                    >
                      <CheckCircle className="w-5 h-5 text-[#2D6A4F] flex-shrink-0 mt-0.5" weight="duotone" />
                      <div className="space-y-1">
                        <h4 className="text-sm font-semibold text-[#1A1A1A]">
                          Sent to {displayName}
                        </h4>
                        <p className="text-xs text-[#6B6B66] leading-relaxed">
                          They'll receive a secure link to sign via Aadhaar OTP.
                        </p>
                      </div>
                    </motion.div>

                    {/* Request ID row */}
                    <motion.div variants={itemVariants} className="space-y-1.5">
                      <label className="text-[11px] font-semibold text-[#8A8A88] uppercase tracking-wider block">
                        Request ID
                      </label>
                      <div className="flex items-center gap-2">
                        <code className="flex-1 bg-[#F5F5F3] text-xs font-mono text-[#1A1A1A] py-1.5 px-3 rounded border border-[#E8E8E6] select-all truncate">
                          {successData.signature_request_id}
                        </code>
                        <button
                          type="button"
                          onClick={handleCopy}
                          className="h-8 w-8 rounded bg-white border border-[#E8E8E6] flex items-center justify-center text-[#8A8A88] hover:text-[#1A1A1A] hover:bg-[#F5F5F3] transition-all duration-150 active:scale-95 shadow-sm"
                          title="Copy Request ID"
                        >
                          {copied ? (
                            <Check className="w-4 h-4 text-[#2D6A4F]" weight="bold" />
                          ) : (
                            <Copy className="w-4 h-4" />
                          )}
                        </button>
                      </div>
                    </motion.div>

                    {/* Sign contract button */}
                    {successData.signer_url && (
                      <motion.div variants={itemVariants} className="pt-2">
                        <a
                          href={successData.signer_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="w-full h-11 bg-[#0F2B5B] hover:bg-[#1A3A6E] text-white rounded-lg font-semibold text-sm flex items-center justify-center gap-2 shadow-[0_1px_2px_rgba(0,0,0,0.04)] transition-all duration-150 active:scale-95"
                        >
                          <span>Sign contract</span>
                        </a>
                      </motion.div>
                    )}

                    {/* Action row */}
                    <motion.div variants={itemVariants} className="flex items-center justify-between border-t border-[#E8E8E6] pt-4">
                      <button
                        type="button"
                        onClick={() => router.push(`/status?signature_request_id=${successData.signature_request_id}`)}
                        className="text-sm font-semibold text-[#0F2B5B] hover:underline flex items-center cursor-pointer"
                      >
                        Track now →
                      </button>
                      <button
                        type="button"
                        onClick={handleSendAnother}
                        className="text-sm text-[#8A8A88] hover:text-[#1A1A1A] transition-colors cursor-pointer"
                      >
                        Send another
                      </button>
                    </motion.div>

                    {/* Auto-redirect indicator */}
                    <motion.div variants={itemVariants} className="space-y-2 pt-2">
                      <div className="flex justify-between items-center text-xs text-[#8A8A88]">
                        <span />
                        <span>Redirecting to tracker...</span>
                      </div>
                      <div className="w-full h-[2px] bg-[#F5F5F3] rounded-full overflow-hidden">
                        <motion.div
                          initial={{ width: "100%" }}
                          animate={{ width: "0%" }}
                          transition={{ duration: 4, ease: "linear" }}
                          className="h-full bg-[#2D6A4F]"
                        />
                      </div>
                    </motion.div>
                  </motion.div>
                ) : (
                  /* Form state */
                  <motion.div
                    key="form"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="space-y-6"
                  >
                    {/* Header */}
                    <div className="space-y-1">
                      <h2 className="text-[24px] font-medium tracking-tight text-[#1A1A1A] font-serif leading-[1.3]">
                        Send a contract
                      </h2>
                      <p className="text-sm text-[#6B6B66] leading-relaxed">
                        Upload a PDF and we'll send a secure signing link.
                      </p>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-5">
                      {/* Document Upload */}
                      <div className="space-y-1.5">
                        <label className="text-[11px] font-semibold text-[#8A8A88] uppercase tracking-wider block">
                          Contract PDF
                        </label>
                        <FileUpload
                          onFileSelect={handleFileSelect}
                          selectedFile={file}
                          onClear={handleFileClear}
                          error={fileError}
                          disabled={loading}
                        />
                      </div>

                      {/* Display Name */}
                      <div className="space-y-1.5">
                        <label htmlFor="displayName" className="text-[11px] font-semibold text-[#8A8A88] uppercase tracking-wider block">
                          SIGNER NAME
                        </label>
                        <input
                          id="displayName"
                          type="text"
                          value={displayName}
                          onChange={handleNameChange}
                          disabled={loading}
                          placeholder="John Doe"
                          className={`w-full bg-[#F5F5F3] border border-transparent rounded-lg py-3 px-4 text-sm text-[#1A1A1A] placeholder-[#8A8A88] transition-all duration-200 focus:bg-white focus:border-[#0F2B5B] focus:ring-4 focus:ring-[#0F2B5B]/10 focus:outline-none ${
                            nameError ? "border-[#C0392B] bg-[#FDEDEC]" : ""
                          }`}
                        />
                        {nameError && <p className="text-xs font-semibold text-[#C0392B] mt-1">{nameError}</p>}
                      </div>

                      {/* Phone Number with Prefix */}
                      <div className="space-y-1.5">
                        <label htmlFor="phone" className="text-[11px] font-semibold text-[#8A8A88] uppercase tracking-wider block">
                          PHONE NUMBER
                        </label>
                        <div className="relative flex items-center">
                          <span className="absolute left-4 text-sm font-semibold text-[#8A8A88] select-none">
                            +91
                          </span>
                          <input
                            id="phone"
                            type="tel"
                            value={phone}
                            onChange={handlePhoneChange}
                            disabled={loading}
                            placeholder="9876543210"
                            maxLength={10}
                            className={`w-full bg-[#F5F5F3] border border-transparent rounded-lg py-3 pl-12 pr-4 text-sm text-[#1A1A1A] placeholder-[#8A8A88] transition-all duration-200 focus:bg-white focus:border-[#0F2B5B] focus:ring-4 focus:ring-[#0F2B5B]/10 focus:outline-none ${
                              phoneError ? "border-[#C0392B] bg-[#FDEDEC]" : ""
                            }`}
                          />
                        </div>
                        {phoneError && <p className="text-xs font-semibold text-[#C0392B] mt-1">{phoneError}</p>}
                      </div>

                      {/* Submit Button wrapper */}
                      <div className="pt-2 flex justify-end">
                        <button
                          type="submit"
                          disabled={loading}
                          className={`w-full sm:w-auto min-w-[180px] h-12 px-6 bg-[#0F2B5B] hover:bg-[#1A3A6E] text-white rounded-lg font-medium text-sm transition-all duration-150 active:scale-[0.98] flex items-center justify-center gap-2 shadow-[0_1px_2px_rgba(0,0,0,0.04)] ${
                            loading ? "opacity-[0.3]" : ""
                          }`}
                        >
                          {loading ? (
                            <>
                              <LoadingSpinner className="text-white" size={16} />
                              <span>Processing...</span>
                            </>
                          ) : (
                            <span>Send for signature</span>
                          )}
                        </button>
                      </div>
                    </form>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            
          </div>
        </main>

        {/* Minimal Footer */}
        <footer className="w-full h-16 flex flex-col items-center justify-center border-t border-[#E8E8E6] bg-[#FAFAF8] text-xs text-[#8A8A88] select-none">
          <span>Built with care for secure contracts</span>
        </footer>
      </div>
    </>
  );
}
