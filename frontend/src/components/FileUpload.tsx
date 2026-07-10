"use client";

import React, { useRef, useState, useEffect } from "react";
import { UploadSimple, FilePdf, X } from "@phosphor-icons/react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import { scaleIn, fadeIn } from "@/lib/animations";

interface FileUploadProps {
  onFileSelect: (file: File) => void;
  selectedFile: File | null;
  onClear: () => void;
  error: string | null;
  disabled?: boolean;
}

function parsePdfPageCount(buffer: ArrayBuffer): number {
  const str = new TextDecoder("ascii").decode(new Uint8Array(buffer));
  const matches = str.match(/\/Count\s+(\d+)/g);
  if (matches) {
    const m = matches[matches.length - 1].match(/\/Count\s+(\d+)/);
    if (m) {
      const n = parseInt(m[1], 10);
      if (n > 0 && n < 10000) return n;
    }
  }
  const typeMatches = str.match(/\/Type\s*\/Pages\s*\/Count\s*(\d+)/g);
  if (typeMatches) {
    const m = typeMatches[typeMatches.length - 1].match(/\/Count\s*(\d+)/);
    if (m) return parseInt(m[1], 10);
  }
  return 1;
}

export function FileUpload({
  onFileSelect,
  selectedFile,
  onClear,
  error,
  disabled = false,
}: FileUploadProps) {
  const [isDragOver, setIsDragOver] = useState(false);
  const [pageCount, setPageCount] = useState<number | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!selectedFile) { setPageCount(null); return; }
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        setPageCount(parsePdfPageCount(e.target?.result as ArrayBuffer));
      } catch {
        setPageCount(1);
      }
    };
    reader.readAsArrayBuffer(selectedFile);
  }, [selectedFile]);

  const validateAndSelectFile = (file: File) => {
    if (file.type !== "application/pdf") {
      alert("Invalid file format. Please upload a PDF document.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      alert("File size exceeds the 10MB limit.");
      return;
    }
    onFileSelect(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    if (disabled || !e.dataTransfer.files.length) return;
    validateAndSelectFile(e.dataTransfer.files[0]);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.length) validateAndSelectFile(e.target.files[0]);
  };

  return (
    <div className="w-full">
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept="application/pdf"
        className="hidden"
        disabled={disabled}
      />

      <AnimatePresence mode="wait">
        {selectedFile ? (
          <motion.div
            key="preview"
            {...scaleIn}
            className="flex flex-col sm:flex-row items-center sm:items-start gap-5 p-5 border border-[#E8E8E6] bg-white rounded-xl text-sm shadow-[var(--shadow-card)]"
          >
            <div className="relative flex-shrink-0">
              <div className="relative w-[120px] h-[160px] bg-white border border-[#E8E8E6] rounded-lg shadow-sm overflow-hidden flex flex-col justify-between folded-corner">
                <div className="h-5 border-b border-[#E8E8E6] bg-[#F5F5F3] flex items-center px-2 space-x-1">
                  <span className="w-1 h-1 rounded-full bg-[#D8D8D6]" />
                  <span className="w-1 h-1 rounded-full bg-[#D8D8D6]" />
                  <span className="w-1 h-1 rounded-full bg-[#D8D8D6]" />
                </div>
                <div className="flex-1 flex items-center justify-center pt-2">
                  <FilePdf className="w-8 h-8 text-[#C0392B]" weight="duotone" />
                </div>
                <div className="absolute bottom-2 right-2 text-[10px] font-semibold bg-[#1A1A1A] text-white px-1.5 py-0.5 rounded shadow-sm z-10">
                  {pageCount !== null ? `${pageCount} page${pageCount > 1 ? "s" : ""}` : "PDF"}
                </div>
              </div>

              <button
                type="button"
                onClick={onClear}
                disabled={disabled}
                className="absolute -top-2 -right-2 w-6 h-6 rounded-full bg-white border border-[#E8E8E6] flex items-center justify-center hover:bg-[#FDEDEC] text-[#8A8A88] hover:text-[#C0392B] transition-colors duration-150 shadow-md cursor-pointer z-20"
                aria-label="Remove file"
              >
                <X className="w-3 h-3" weight="bold" />
              </button>
            </div>

            <div className="flex-1 min-w-0 text-center sm:text-left space-y-1 pt-2">
              <p className="font-semibold text-sm text-[#1A1A1A] truncate max-w-[240px] mx-auto sm:mx-0">
                {selectedFile.name}
              </p>
              <p className="text-xs text-[#8A8A88]">
                {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
              </p>
            </div>
          </motion.div>
        ) : (
          <motion.button
            key="dropzone"
            {...fadeIn}
            type="button"
            onClick={() => !disabled && fileInputRef.current?.click()}
            onDragOver={(e) => { e.preventDefault(); if (!disabled) setIsDragOver(true); }}
            onDragLeave={() => setIsDragOver(false)}
            onDrop={handleDrop}
            disabled={disabled}
            className={cn(
              "w-full flex flex-col items-center justify-center p-8 border-2 border-dashed rounded-xl text-center transition-all duration-200",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0F2B5B] focus-visible:ring-offset-2",
              isDragOver && "border-[#0F2B5B] bg-[#F0F4F8] scale-[1.01]",
              error && !isDragOver && "border-[#C0392B] bg-[#FDEDEC]",
              !isDragOver && !error && "border-[#D8D8D6] bg-[#FAFAF8] hover:border-[#8A8A88]",
              disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"
            )}
          >
            <UploadSimple
              size={32}
              className={cn(
                "transition-colors duration-200",
                isDragOver ? "text-[#0F2B5B]" : error ? "text-[#C0392B]" : "text-[#8A8A88]"
              )}
              weight="duotone"
            />
            <div className="mt-4 text-sm font-semibold text-[#1A1A1A]">Drop your PDF here</div>
            <div className="text-xs text-[#8A8A88] mt-1">
              or <span className="text-[#0F2B5B] hover:underline font-medium">click to browse</span>
            </div>
            <p className="mt-2 text-xs text-[#8A8A88]">Up to 10MB</p>
            {error && <p className="mt-3 text-xs font-semibold text-[#C0392B] animate-fade-in">{error}</p>}
          </motion.button>
        )}
      </AnimatePresence>
    </div>
  );
}
