"use client";

import React from "react";
import { Spinner } from "@phosphor-icons/react";

interface LoadingSpinnerProps {
  className?: string;
  size?: number;
}

export function LoadingSpinner({
  className = "",
  size = 20,
}: LoadingSpinnerProps) {
  return (
    <Spinner
      size={size}
      className={`animate-spin text-current ${className}`}
      weight="bold"
    />
  );
}
