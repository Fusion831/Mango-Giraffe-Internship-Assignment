"use client";

import React from "react";
import { Check, X } from "@phosphor-icons/react";

interface StatusBadgeProps {
  status: string;
  className?: string;
}

export function StatusBadge({ status, className = "" }: StatusBadgeProps) {
  const getStatusConfig = (statusVal: string) => {
    const s = statusVal.toLowerCase();
    if (s === "sign_complete" || s === "sign_completed" || s === "signed") {
      return {
        label: "Signed",
        bgColor: "bg-[#E8F5E9]",
        textColor: "text-[#2D6A4F]",
        borderColor: "border-[#E8F5E9]",
        dotColor: "bg-[#2D6A4F]",
        ringColor: "ring-[#2D6A4F]/30",
        icon: <Check className="w-3.5 h-3.5 text-[#2D6A4F] mr-1" weight="bold" />,
        isPending: false,
      };
    }
    if (s === "failed" || s === "error" || s === "declined" || s === "expired") {
      return {
        label: "Failed",
        bgColor: "bg-[#FDEDEC]",
        textColor: "text-[#C0392B]",
        borderColor: "border-[#FDEDEC]",
        dotColor: "bg-[#C0392B]",
        ringColor: "ring-[#C0392B]/30",
        icon: <X className="w-3.5 h-3.5 text-[#C0392B] mr-1" weight="bold" />,
        isPending: false,
      };
    }
    // Default to pending
    return {
      label: "Pending",
      bgColor: "bg-[#FFF8E1]",
      textColor: "text-[#B8860B]",
      borderColor: "border-[#FFF8E1]",
      dotColor: "bg-[#B8860B]",
      ringColor: "ring-[#B8860B]/30",
      icon: null,
      isPending: true,
    };
  };

  const config = getStatusConfig(status);

  return (
    <div
      className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold border ${config.bgColor} ${config.textColor} ${config.borderColor} shadow-[0_1px_2px_rgba(0,0,0,0.02)] ${className}`}
    >
      {config.icon}
      
      {/* 8px dot with 2px ring at 30% opacity */}
      {!config.icon && (
        <span className="relative flex h-2 w-2 mr-1.5">
          <span
            className={`absolute inline-flex h-full w-full rounded-full opacity-30 ring-2 ${config.ringColor} ${
              config.isPending ? "animate-pulse-dot" : ""
            }`}
          />
          <span className={`relative inline-flex rounded-full h-2 w-2 ${config.dotColor}`} />
        </span>
      )}
      
      <span>{config.label}</span>
    </div>
  );
}
