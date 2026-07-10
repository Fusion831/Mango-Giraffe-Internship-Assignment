import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function saveRecentRequests(items: unknown[]) {
  try {
    localStorage.setItem("recent_requests", JSON.stringify(items));
  } catch {}
}

export function loadRecentRequests<T>(): T[] {
  try {
    const stored = localStorage.getItem("recent_requests");
    return stored ? JSON.parse(stored) : [];
  } catch {
    return [];
  }
}
