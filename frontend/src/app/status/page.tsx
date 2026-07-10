"use client";

import React, { useState, useEffect, useRef, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { Navbar } from "@/components/Navbar";
import { StatusBadge } from "@/components/StatusBadge";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { useToast } from "@/components/Toast";
import { getSignatureStatus, downloadContract, SignatureStatusResponse } from "@/lib/api";
import { 
  MagnifyingGlass, 
  UploadSimple, 
  Link as LinkIcon, 
  PencilSimple, 
  Check, 
  X, 
  FileArrowDown, 
  FileText 
} from "@phosphor-icons/react";

interface RecentRequest {
  id: string;
  name: string;
  status: string;
  timestamp: string;
}

function getRelativeTime(dateString: string) {
  try {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    if (diffMins < 1) return "just now";
    if (diffMins < 60) return `${diffMins}m ago`;
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    return date.toLocaleDateString(undefined, { month: "short", day: "numeric" });
  } catch (e) {
    return "";
  }
}

function StatusPageContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { showToast } = useToast();
  const queryRequestId = searchParams.get("signature_request_id") || searchParams.get("requestId");

  const [inputRequestId, setInputRequestId] = useState("");
  const [activeRequestId, setActiveRequestId] = useState<string | null>(null);

  // Status fetch results
  const [statusData, setStatusData] = useState<SignatureStatusResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [retryCount, setRetryCount] = useState(0);

  // Polling state
  const [isPolling, setIsPolling] = useState(false);
  const [pollingErrorCount, setPollingErrorCount] = useState(0);

  // Download state
  const [downloading, setDownloading] = useState(false);
  const [downloadSuccess, setDownloadSuccess] = useState(false);

  // Recent requests sidebar list
  const [recentRequests, setRecentRequests] = useState<RecentRequest[]>([]);

  // Ref to track latest status for polling closure
  const statusRef = useRef<string | null>(null);
  statusRef.current = statusData?.status || null;

  // Search input reference for keyboard shortcut
  const searchInputRef = useRef<HTMLInputElement>(null);

  // Load recent requests from localStorage on mount
  useEffect(() => {
    try {
      const stored = localStorage.getItem("recent_requests");
      if (stored) {
        setRecentRequests(JSON.parse(stored));
      }
    } catch (e) {
      console.error("Failed to load recent requests", e);
    }
  }, []);

  // Keyboard shortcut listener (Cmd+K or Ctrl+K)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        searchInputRef.current?.focus();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  // Set active request ID from query params if present on mount/update
  useEffect(() => {
    if (queryRequestId) {
      setActiveRequestId(queryRequestId);
      setInputRequestId(queryRequestId);
    }
  }, [queryRequestId]);

  // Fetch status on activeRequestId change
  useEffect(() => {
    if (!activeRequestId) return;

    const fetchStatus = async (isPollCall = false) => {
      if (!isPollCall) setLoading(true);
      try {
        const data = await getSignatureStatus(activeRequestId);
        setStatusData(data);
        setError(null);
        setPollingErrorCount(0);

        // Update local state and sync back to recent requests list
        setRecentRequests((prev) => {
          const matched = prev.find((r) => r.id === activeRequestId);
          let updated = [...prev];
          if (matched) {
            updated = prev.map((r) =>
              r.id === activeRequestId ? { ...r, status: data.status } : r
            );
          } else {
            updated = [
              {
                id: activeRequestId,
                name: "Tracked Request",
                status: data.status,
                timestamp: new Date().toISOString(),
              },
              ...prev,
            ].slice(0, 6);
          }
          localStorage.setItem("recent_requests", JSON.stringify(updated));
          return updated;
        });

        // Check if signing is complete
        const isComplete =
          data.status === "sign_complete" || data.status === "sign_completed";

        if (isComplete) {
          setIsPolling(false);
        } else {
          setIsPolling(true);
        }
      } catch (err: any) {
        if (isPollCall) {
          setPollingErrorCount((prev) => prev + 1);
          if (pollingErrorCount >= 5) {
            setIsPolling(false);
            showToast("error", "Polling Stopped", "Maximum retry limit exceeded.");
          }
        } else {
          setError(err.message || "Failed to fetch signature status.");
          setStatusData(null);
          setIsPolling(false);
          showToast("error", "Tracking Error", err.message || "Could not retrieve status.");
        }
      } finally {
        if (!isPollCall) setLoading(false);
      }
    };

    fetchStatus(false);

    // Set up polling if not already complete
    let intervalId: NodeJS.Timeout;
    if (
      statusRef.current !== "sign_complete" &&
      statusRef.current !== "sign_completed"
    ) {
      setIsPolling(true);
      intervalId = setInterval(() => {
        const isComplete =
          statusRef.current === "sign_complete" ||
          statusRef.current === "sign_completed";
        if (isComplete) {
          clearInterval(intervalId);
          setIsPolling(false);
          return;
        }
        fetchStatus(true);
      }, 5000);
    }

    return () => {
      if (intervalId) clearInterval(intervalId);
      setIsPolling(false);
    };
  }, [activeRequestId, pollingErrorCount, retryCount]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputRequestId.trim()) return;
    router.push(`/status?signature_request_id=${inputRequestId.trim()}`);
  };

  const handleDownload = async () => {
    if (!activeRequestId) return;
    setDownloading(true);

    try {
      const blob = await downloadContract(activeRequestId);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `signed_${activeRequestId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      // Download complete animation checkmark trigger
      setDownloadSuccess(true);
      showToast("success", "Download Complete", "Signed PDF downloaded successfully.");
      setTimeout(() => setDownloadSuccess(false), 2000);
    } catch (err: any) {
      showToast("error", "Download Failed", err.message || "Failed to stream signed contract.");
    } finally {
      setDownloading(false);
    }
  };

  const selectRecent = (id: string) => {
    router.push(`/status?signature_request_id=${id}`);
  };

  const handleRetry = () => {
    setError(null);
    setLoading(true);
    setRetryCount((prev) => prev + 1);
  };

  const isComplete =
    statusData?.status === "sign_complete" ||
    statusData?.status === "sign_completed";

  const isFailed = 
    statusData?.status === "failed" || 
    statusData?.status === "expired" || 
    statusData?.status === "declined";

  return (
    <>
      <Navbar />
      
      <div className="pt-16 flex-1 flex flex-col justify-between min-h-[calc(100vh-64px)]">
        
        <main className="mx-auto w-full max-w-5xl px-4 sm:px-6 lg:px-8 py-10 flex-1">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            
            {/* Left Sidebar Column (40% desktop split) */}
            <aside className="lg:col-span-4 space-y-4">
              <div className="border-b border-[#E8E8E6] pb-2">
                <label className="text-[11px] font-semibold text-[#8A8A88] uppercase tracking-wider">
                  Recent
                </label>
              </div>

              {recentRequests.length === 0 ? (
                /* Empty Sidebar Illustration */
                <div className="border border-dashed border-[#E8E8E6] rounded-xl p-8 text-center bg-white shadow-[0_1px_2px_rgba(0,0,0,0.02)] flex flex-col items-center justify-center space-y-3">
                  <FileText className="w-10 h-10 text-[#E8E8E6]" weight="duotone" />
                  <p className="text-sm text-[#8A8A88] font-medium">No recent requests</p>
                </div>
              ) : (
                <div className="space-y-2">
                  {recentRequests.map((item) => {
                    const isSelected = activeRequestId === item.id;
                    return (
                      <button
                        key={item.id}
                        onClick={() => selectRecent(item.id)}
                        className={`w-full text-left p-3.5 border rounded-xl flex flex-col space-y-1.5 transition-all duration-200 shadow-[0_1px_2px_rgba(0,0,0,0.02)] ${
                          isSelected
                            ? "bg-[#F0F0EE] border-[#0F2B5B] shadow-[0_2px_4px_rgba(0,0,0,0.04)]"
                            : "bg-white border-[#E8E8E6] hover:border-[#D8D8D6] hover:-translate-y-[1px]"
                        }`}
                      >
                        <div className="flex items-center justify-between w-full">
                          <span className="font-mono text-xs font-semibold text-[#1A1A1A]">
                            {item.id.slice(0, 8)}...
                          </span>
                          <span className="text-[10px] text-[#8A8A88]">
                            {getRelativeTime(item.timestamp)}
                          </span>
                        </div>
                        <div className="flex items-center justify-between w-full">
                          <span className="text-xs text-[#6B6B66] truncate max-w-[120px]">
                            {item.name}
                          </span>
                          <StatusBadge status={item.status} className="scale-90 origin-right" />
                        </div>
                      </button>
                    );
                  })}
                </div>
              )}
            </aside>

            {/* Right Status Column (60% desktop split) */}
            <section className="lg:col-span-8 space-y-6">
              
              {/* Search Bar Input */}
              <div className="bg-white border border-[#E8E8E6] rounded-xl p-5 shadow-[0_1px_2px_rgba(0,0,0,0.02)] space-y-4">
                <div className="space-y-1">
                  <h2 className="text-[24px] font-medium tracking-tight text-[#1A1A1A] font-serif leading-[1.3]">
                    Track signature
                  </h2>
                  <p className="text-sm text-[#6B6B66] leading-relaxed">
                    Enter a request ID to check status and download.
                  </p>
                </div>

                <form onSubmit={handleSubmit} className="flex gap-2 relative">
                  <div className="relative flex-1 flex items-center">
                    <MagnifyingGlass className="absolute left-4 w-4 h-4 text-[#8A8A88]" />
                    <input
                      ref={searchInputRef}
                      type="text"
                      placeholder="Paste a request ID..."
                      value={inputRequestId}
                      onChange={(e) => setInputRequestId(e.target.value)}
                      className="w-full bg-[#F5F5F3] border border-transparent rounded-lg py-2.5 pl-11 pr-16 text-sm text-[#1A1A1A] placeholder-[#8A8A88] focus:bg-white focus:border-[#0F2B5B] focus:ring-4 focus:ring-[#0F2B5B]/10 focus:outline-none transition-all duration-200"
                    />
                    {/* Keyboard Shortcut Hint */}
                    <kbd className="absolute right-4 hidden sm:inline-flex items-center gap-0.5 px-1.5 py-0.5 rounded border border-[#E8E8E6] bg-white text-[10px] font-medium text-[#8A8A88] shadow-sm select-none pointer-events-none">
                      ⌘K
                    </kbd>
                  </div>
                  
                  <button
                    type="submit"
                    disabled={!inputRequestId.trim()}
                    className="h-10 px-5 bg-[#0F2B5B] hover:bg-[#1A3A6E] text-white rounded-lg font-medium text-sm transition-all duration-150 active:scale-95 disabled:opacity-50 cursor-pointer"
                  >
                    Check status
                  </button>
                </form>
              </div>

              {/* Status details view panel */}
              {activeRequestId ? (
                /* Display Loader, Error, or Active Tracking Card */
                <div className="space-y-6">
                  {loading && !statusData && !error && (
                    /* Shimmer Skeleton Loader */
                    <div className="bg-white border border-[#E8E8E6] rounded-xl p-6 space-y-6 shadow-[0_1px_2px_rgba(0,0,0,0.02)] animate-pulse">
                      <div className="space-y-2">
                        <div className="h-4 bg-[#F5F5F3] rounded w-1/3" />
                        <div className="h-3 bg-[#F5F5F3] rounded w-1/4" />
                      </div>
                      <div className="h-[1px] bg-[#E8E8E6]" />
                      <div className="space-y-4">
                        <div className="h-8 bg-[#F5F5F3] rounded" />
                        <div className="h-20 bg-[#F5F5F3] rounded" />
                      </div>
                    </div>
                  )}

                  {error && !loading && (
                    /* Enhancement 4: Error fallback and Try again button */
                    <div className="bg-white border border-[#E8E8E6] rounded-xl p-8 text-center shadow-[0_1px_2px_rgba(0,0,0,0.02)] flex flex-col items-center justify-center space-y-4 animate-slide-up">
                      <div className="text-sm font-semibold text-[#C0392B]">
                        Hmm, that didn't work. Let's try again.
                      </div>
                      <p className="text-xs text-[#8A8A88] max-w-xs mx-auto leading-relaxed">
                        {error}
                      </p>
                      <div className="pt-2">
                        <button
                          type="button"
                          onClick={handleRetry}
                          className="h-10 px-6 bg-white border border-[#E8E8E6] hover:bg-[#F5F5F3] text-[#0F2B5B] font-semibold text-sm rounded-lg transition-all duration-150 active:scale-95 shadow-[0_1px_2px_rgba(0,0,0,0.02)] cursor-pointer"
                        >
                          Try again
                        </button>
                      </div>
                    </div>
                  )}

                  {statusData && !error && (
                    <div className="bg-white border border-[#E8E8E6] rounded-xl p-6 shadow-[0_1px_2px_rgba(0,0,0,0.02)] space-y-6 animate-slide-up">
                      
                      {/* Active Tracking Header */}
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#E8E8E6] pb-4">
                        <div className="space-y-1">
                          <p className="font-mono text-xs text-[#8A8A88] select-all">
                            ID: {activeRequestId}
                          </p>
                          {statusData.signedAt && (
                            <p className="text-[11px] text-[#8A8A88]">
                              Created: {new Date(statusData.signedAt).toLocaleString()}
                            </p>
                          )}
                        </div>
                        <div className="flex items-center gap-2">
                          {isPolling && (
                            <span className="flex items-center gap-1 text-[11px] text-[#8A8A88] font-semibold">
                              <LoadingSpinner size={12} className="text-[#B8860B]" />
                              Polling
                            </span>
                          )}
                          <StatusBadge status={statusData.status} />
                        </div>
                      </div>

                      {/* Timeline View (Vertical) */}
                      <div className="relative pl-6 space-y-6">
                        {/* Vertical line indicator */}
                        <div className="absolute left-[11px] top-2 bottom-2 w-0.5 bg-[#E8E8E6]" />
                        
                        {/* Completed portion of vertical line */}
                        <div 
                          className="absolute left-[11px] top-2 w-0.5 bg-[#0F2B5B] transition-all duration-500"
                          style={{
                            height: isComplete ? "calc(100% - 16px)" : "50%",
                          }}
                        />

                        {/* Step 1: Document Uploaded */}
                        <TimelineStep
                          title="Document Uploaded"
                          timestamp="Verified PDF received"
                          status={isFailed ? "failed" : "completed"}
                        />

                        {/* Step 2: Link Generated */}
                        <TimelineStep
                          title="Link Generated"
                          timestamp="eSign credentials prepared"
                          status={isFailed ? "failed" : "completed"}
                        />

                        {/* Step 3: Awaiting Signature */}
                        <TimelineStep
                          title="Awaiting Signature"
                          timestamp={isComplete ? "Aadhaar OTP verified" : isFailed ? "Failed" : "Checking for updates..."}
                          status={isComplete ? "completed" : isFailed ? "failed" : "current"}
                        />

                        {/* Step 4: Signed */}
                        <TimelineStep
                          title="Signature Completed"
                          timestamp={isComplete ? "Contract secured" : "Awaiting verification"}
                          status={isComplete ? "completed" : "future"}
                        />
                      </div>

                      {/* Sign Section (appears when signature is pending) */}
                      {!isComplete && !isFailed && statusData.signerUrl && (
                        <div className="border border-[#0F2B5B]/10 bg-[#F4F7FB] rounded-xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 animate-fade-in">
                          <div className="flex items-center gap-3">
                            <div className="p-2.5 bg-[#E1EBF7] rounded-lg">
                              <PencilSimple className="w-8 h-8 text-[#0F2B5B]" weight="duotone" />
                            </div>
                            <div>
                              <h4 className="text-sm font-semibold text-[#1A1A1A]">
                                Signature pending
                              </h4>
                              <p className="text-xs text-[#6B6B66] mt-0.5">
                                Sign the document using secure Aadhaar eSign.
                              </p>
                            </div>
                          </div>

                          <a
                            href={statusData.signerUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="w-full sm:w-auto h-10 px-5 bg-[#0F2B5B] hover:bg-[#1A3A6E] text-white rounded-lg font-semibold text-sm flex items-center justify-center gap-2 shadow-[0_1px_2px_rgba(0,0,0,0.04)] transition-all duration-200 active:scale-95 cursor-pointer text-center"
                          >
                            <span>Sign contract</span>
                          </a>
                        </div>
                      )}

                      {/* Download Section (appears only when signed) */}
                      {isComplete && (
                        <div className="border border-[#2D6A4F]/20 bg-[#F5FBF7] rounded-xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 animate-fade-in">
                          <div className="flex items-center gap-3">
                            <div className="p-2.5 bg-[#E8F5E9] rounded-lg">
                              <FileArrowDown className="w-8 h-8 text-[#2D6A4F]" weight="duotone" />
                            </div>
                            <div>
                              <h4 className="text-sm font-semibold text-[#1A1A1A]">
                                Signed document ready
                              </h4>
                              <p className="text-xs text-[#6B6B66] mt-0.5">
                                PDF verified and secured via Aadhaar eSign.
                              </p>
                            </div>
                          </div>

                          <button
                            onClick={handleDownload}
                            disabled={downloading}
                            className="w-full sm:w-auto h-10 px-5 bg-[#2D6A4F] hover:bg-[#1B4332] text-white rounded-lg font-medium text-sm flex items-center justify-center gap-2 shadow-[0_1px_2px_rgba(0,0,0,0.04)] transition-all duration-200 active:scale-95 cursor-pointer"
                          >
                            {downloading ? (
                              <LoadingSpinner className="text-white" size={14} />
                            ) : downloadSuccess ? (
                              <Check className="w-4 h-4 text-white" weight="bold" />
                            ) : (
                              <FileArrowDown className="w-4 h-4 text-white" weight="bold" />
                            )}
                            <span>{downloadSuccess ? "Downloaded" : "Get signed document"}</span>
                          </button>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                /* Enhancement 3: Crafted Custom Empty State Illustration */
                <div className="border border-dashed border-[#E8E8E6] rounded-xl p-12 text-center bg-white shadow-[0_1px_2px_rgba(0,0,0,0.02)] flex flex-col items-center justify-center animate-fade-in">
                  <svg 
                    className="w-[100px] h-[100px]" 
                    viewBox="0 0 100 100" 
                    fill="none" 
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    {/* Stylized Document (2px stroke, no fill, rounded line caps) */}
                    <rect 
                      x="25" 
                      y="20" 
                      width="50" 
                      height="60" 
                      rx="4" 
                      stroke="#D8D8D6" 
                      strokeWidth="2" 
                      strokeLinecap="round" 
                    />
                    <line x1="37" y1="36" x2="63" y2="36" stroke="#D8D8D6" strokeWidth="2" strokeLinecap="round" />
                    <line x1="37" y1="48" x2="63" y2="48" stroke="#D8D8D6" strokeWidth="2" strokeLinecap="round" />
                    <line x1="37" y1="60" x2="53" y2="60" stroke="#D8D8D6" strokeWidth="2" strokeLinecap="round" />
                    
                    {/* Stylized Pen hovering with animate-bob-pen keyframes */}
                    <g className="animate-bob-pen" style={{ transformOrigin: "center" }}>
                      <path 
                        d="M60 45 L78 27 C79.5 25.5 79.5 23 78 21.5 C76.5 20 74 20 72.5 21.5 L54.5 39.5 L52 47.5 L60 45 Z" 
                        stroke="#D8D8D6" 
                        strokeWidth="2" 
                        strokeLinecap="round" 
                        strokeLinejoin="round" 
                      />
                      <path d="M54.5 39.5 L60 45" stroke="#D8D8D6" strokeWidth="2" />
                    </g>
                  </svg>
                  
                  <h3 className="text-lg font-medium text-[#8A8A88] font-serif mt-6">
                    Waiting for a signature...
                  </h3>
                  <p className="text-sm text-[#8A8A88] max-w-xs mx-auto leading-relaxed mt-2">
                    Track a request above, or send your first contract.
                  </p>

                  <div className="pt-6">
                    <button
                      onClick={() => router.push("/upload")}
                      className="h-10 px-6 bg-white border border-[#E8E8E6] hover:bg-[#F5F5F3] text-[#0F2B5B] font-semibold text-sm rounded-lg transition-all duration-150 active:scale-98 shadow-[0_1px_2px_rgba(0,0,0,0.02)] cursor-pointer"
                    >
                      Send a contract
                    </button>
                  </div>
                </div>
              )}

            </section>
            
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

interface TimelineStepProps {
  title: string;
  timestamp: string;
  status: "completed" | "current" | "future" | "failed";
}

function TimelineStep({ title, timestamp, status }: TimelineStepProps) {
  const styles = {
    completed: {
      dotBg: "bg-[#0F2B5B]",
      dotBorder: "border-[#0F2B5B]",
      titleColor: "text-[#1A1A1A]",
      textColor: "text-[#6B6B66]",
      icon: <Check className="w-3 h-3 text-white" weight="bold" />,
    },
    current: {
      dotBg: "bg-[#C4704B]",
      dotBorder: "border-[#C4704B]",
      titleColor: "text-[#C4704B] font-semibold",
      textColor: "text-[#C4704B]/80",
      icon: <span className="w-1.5 h-1.5 rounded-full bg-white animate-pulse" />,
    },
    failed: {
      dotBg: "bg-[#C0392B]",
      dotBorder: "border-[#C0392B]",
      titleColor: "text-[#C0392B] font-semibold",
      textColor: "text-[#C0392B]/80",
      icon: <X className="w-3 h-3 text-white" weight="bold" />,
    },
    future: {
      dotBg: "bg-white",
      dotBorder: "border-[#E8E8E6]",
      titleColor: "text-[#8A8A88]",
      textColor: "text-[#8A8A88]/70",
      icon: null,
    },
  }[status];

  return (
    <div className="relative flex items-start gap-4">
      {/* Vertical timeline circle node */}
      <div 
        className={`relative z-10 flex items-center justify-center w-6 h-6 rounded-full border-2 ${styles.dotBorder} ${styles.dotBg} shadow-sm transition-colors duration-300`}
      >
        {styles.icon}
      </div>
      
      {/* Content description */}
      <div className="space-y-0.5">
        <h4 className={`text-xs font-semibold ${styles.titleColor}`}>
          {title}
        </h4>
        <p className={`text-[11px] ${styles.textColor}`}>
          {timestamp}
        </p>
      </div>
    </div>
  );
}

export default function StatusPage() {
  return (
    <Suspense
      fallback={
        <div className="flex flex-col items-center justify-center min-h-screen bg-[#FAFAF8] space-y-2">
          <LoadingSpinner size={24} />
          <p className="text-xs text-[#8A8A88] font-semibold">Loading status portal...</p>
        </div>
      }
    >
      <StatusPageContent />
    </Suspense>
  );
}
