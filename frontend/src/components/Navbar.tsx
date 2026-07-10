"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import React from "react";
import { FileText } from "@phosphor-icons/react";

export function Navbar() {
  const pathname = usePathname();

  const links = [
    { href: "/upload", label: "Upload" },
    { href: "/status", label: "Status" },
  ];

  return (
    <header className="fixed top-0 left-0 right-0 z-40 h-16 w-full border-b border-[#E8E8E6] bg-[#FAFAF8]">
      <div className="mx-auto flex h-full max-w-5xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-8">
          <Link
            href="/"
            className="flex items-center space-x-2 font-medium text-14 text-[#1A1A1A] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0F2B5B] focus-visible:ring-offset-2 transition-transform active:scale-98"
          >
            <FileText className="w-5 h-5 text-[#0F2B5B]" weight="duotone" />
            <span className="font-semibold text-sm tracking-tight">Mango Giraffe eSign</span>
          </Link>
          
          <nav className="flex items-center space-x-2">
            {links.map((link) => {
              const isActive = pathname === link.href;
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`relative px-3 py-1.5 text-sm font-semibold transition-all duration-200 rounded-[6px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0F2B5B] ${
                    isActive
                      ? "text-[#0F2B5B] bg-[#F0F0EE]"
                      : "text-[#6B6B66] hover:text-[#1A1A1A] hover:bg-[#F0F0EE]/50"
                  }`}
                >
                  <span>{link.label}</span>
                  {isActive && (
                    <span className="absolute bottom-0 left-3 right-3 h-[2px] bg-[#0F2B5B]" />
                  )}
                </Link>
              );
            })}
          </nav>
        </div>
      </div>
    </header>
  );
}
