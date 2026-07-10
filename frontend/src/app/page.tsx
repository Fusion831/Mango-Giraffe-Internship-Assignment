"use client";

import React from "react";
import Link from "next/link";
import { 
  ArrowRight, 
  UploadSimple, 
  PencilSimple, 
  ClockClockwise, 
  DownloadSimple 
} from "@phosphor-icons/react";
import { Button } from "@/components/ui/button";
import { Navbar } from "@/components/Navbar";

export default function Home() {
  const steps = [
    {
      number: "01",
      title: "Upload Contract",
      description: "Upload your PDF contract and define the signer credentials.",
      icon: <UploadSimple className="w-6 h-6 text-[#0F2B5B]" weight="duotone" />,
    },
    {
      number: "02",
      title: "Aadhaar eSign",
      description: "Redirect the signer to authorize securely via Aadhaar OTP.",
      icon: <PencilSimple className="w-6 h-6 text-[#0F2B5B]" weight="duotone" />,
    },
    {
      number: "03",
      title: "Real-time Tracking",
      description: "Automatically poll for signature status updates from Setu.",
      icon: <ClockClockwise className="w-6 h-6 text-[#0F2B5B]" weight="duotone" />,
    },
    {
      number: "04",
      title: "Secure Download",
      description: "Stream the verified, signed PDF back directly via proxy.",
      icon: <DownloadSimple className="w-6 h-6 text-[#0F2B5B]" weight="duotone" />,
    },
  ];

  return (
    <>
      <Navbar />
      
      {/* Top spacing to account for fixed 64px nav */}
      <div className="pt-16 flex-1 flex flex-col justify-between">
        
        {/* Main Content Area */}
        <main className="mx-auto w-full max-w-5xl px-4 sm:px-6 lg:px-8 py-12 space-y-16 flex-1 flex flex-col justify-center">
          
          {/* Asymmetric Two-Column Hero */}
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
            
            {/* Left side (60% split) */}
            <div className="lg:col-span-7 space-y-6 animate-fade-in">
              <h1 className="text-[36px] font-medium tracking-tight text-[#1A1A1A] leading-[1.1] font-serif">
                Aadhaar eSign Sandbox Utility
              </h1>
              
              <p className="text-base text-[#6B6B66] leading-relaxed max-w-[480px]">
                Generate eSign requests, complete sandboxed Aadhaar verification, track state updates, and securely download finalized PDF documents.
              </p>
              
              <div className="pt-2">
                <Link href="/upload" passHref>
                  <Button 
                    className="group h-12 px-6 bg-[#0F2B5B] hover:bg-[#1A3A6E] text-white rounded-lg font-medium text-sm transition-all duration-200 active:scale-[0.98] flex items-center gap-2 shadow-[0_1px_2px_rgba(0,0,0,0.04)]"
                  >
                    <span>Get Started</span>
                    <ArrowRight 
                      className="w-4 h-4 transition-transform duration-200 group-hover:translate-x-1" 
                      weight="bold" 
                    />
                  </Button>
                </Link>
              </div>
            </div>
            
            {/* Right side (40% split) — Stylized SVG Workflow Diagram */}
            <div className="lg:col-span-5 flex justify-center lg:justify-end animate-fade-in delay-75">
              <svg 
                className="w-full max-w-[340px] aspect-square text-[#E8E8E6]" 
                viewBox="0 0 340 340" 
                fill="none" 
                xmlns="http://www.w3.org/2000/svg"
              >
                {/* Background Grid Accent */}
                <circle cx="170" cy="170" r="150" stroke="currentColor" strokeWidth="1" strokeDasharray="4 4" />
                <circle cx="170" cy="170" r="100" stroke="currentColor" strokeWidth="1" />
                
                {/* Connecting Path Lines */}
                <path d="M70 170 H270" stroke="currentColor" strokeWidth="2" strokeDasharray="3 3" />
                <path d="M170 70 V270" stroke="currentColor" strokeWidth="2" strokeDasharray="3 3" />

                {/* Abstract Geometric Step Representers */}
                {/* Step 1 Node (Upload) */}
                <g className="cursor-pointer group">
                  <circle cx="170" cy="70" r="22" fill="#FFFFFF" stroke="#0F2B5B" strokeWidth="2" className="transition-all duration-200 group-hover:fill-[#F0F4F8]" />
                  <rect x="163" y="60" width="14" height="20" rx="1.5" stroke="#0F2B5B" strokeWidth="1.5" fill="none" />
                  <line x1="167" y1="67" x2="173" y2="67" stroke="#0F2B5B" strokeWidth="1.5" />
                  <line x1="167" y1="71" x2="173" y2="71" stroke="#0F2B5B" strokeWidth="1.5" />
                </g>

                {/* Step 2 Node (Signer Terracotta Seal Accent) */}
                <g className="cursor-pointer group">
                  <circle cx="270" cy="170" r="22" fill="#FFFFFF" stroke="#C4704B" strokeWidth="2" className="transition-all duration-200 group-hover:fill-[#F5E6DE]" />
                  <circle cx="270" cy="170" r="8" fill="#C4704B" />
                  <path d="M265 174 L275 166" stroke="#FFFFFF" strokeWidth="1.5" />
                </g>

                {/* Step 3 Node (Clock Tracker) */}
                <g className="cursor-pointer group">
                  <circle cx="170" cy="270" r="22" fill="#FFFFFF" stroke="#0F2B5B" strokeWidth="2" className="transition-all duration-200 group-hover:fill-[#F0F4F8]" />
                  <circle cx="170" cy="270" r="10" stroke="#0F2B5B" strokeWidth="1.5" fill="none" />
                  <path d="M170 265 V270 H175" stroke="#0F2B5B" strokeWidth="1.5" strokeLinecap="round" />
                </g>

                {/* Step 4 Node (Download Arrow) */}
                <g className="cursor-pointer group">
                  <circle cx="70" cy="170" r="22" fill="#FFFFFF" stroke="#0F2B5B" strokeWidth="2" className="transition-all duration-200 group-hover:fill-[#F0F4F8]" />
                  <path d="M70 162 V174 M66 170 L70 174 L74 170" stroke="#0F2B5B" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                  <line x1="64" y1="178" x2="76" y2="178" stroke="#0F2B5B" strokeWidth="1.5" />
                </g>

                {/* Center Core Logo/Shield Shape */}
                <rect x="148" y="148" width="44" height="44" rx="8" fill="#0F2B5B" />
                <path d="M165 160 L170 165 L177 157" stroke="#FFFFFF" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                <path d="M158 178 H182" stroke="#FFFFFF" strokeWidth="1.5" strokeOpacity="0.4" />
              </svg>
            </div>
            
          </section>

          {/* Workflow Cards Section */}
          <section className="space-y-6 pt-4 border-t border-[#E8E8E6]">
            
            {/* Section label with Terracotta Accent */}
            <div className="flex items-center gap-2">
              <span className="w-0.5 h-3 bg-[#C4704B] rounded-full" />
              <label className="text-[11px] font-semibold text-[#8A8A88] uppercase tracking-wider">
                ESIGN WORKFLOW
              </label>
            </div>
            
            {/* 4 Steps row with horizontal connecting line on desktop */}
            <div className="relative">
              {/* Desktop horizontal connecting line */}
              <div 
                className="hidden md:block absolute top-[18px] left-[45px] right-[45px] h-[1px] bg-[#E8E8E6] z-0"
                aria-hidden="true"
              >
                {/* Active portion of horizontal line */}
                <div className="w-1/3 h-full bg-[#0F2B5B]" />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-4 gap-6 relative z-10">
                {steps.map((step, index) => (
                  <CardWrapper key={index} step={step} index={index} />
                ))}
              </div>
            </div>
            
          </section>
        </main>
        
        {/* Minimal Footer */}
        <footer className="w-full h-16 flex flex-col items-center justify-center border-t border-[#E8E8E6] bg-[#FAFAF8] text-xs text-[#8A8A88] select-none mt-auto">
          <span>Built with care for secure contracts</span>
        </footer>
      </div>
    </>
  );
}

function CardWrapper({ step, index }: { step: any; index: number }) {
  return (
    <div 
      className="group flex flex-col bg-white border border-[#E8E8E6] rounded-xl p-5 shadow-[0_1px_2px_rgba(0,0,0,0.04),0_4px_8px_rgba(0,0,0,0.02)] hover:shadow-[0_2px_4px_rgba(0,0,0,0.06),0_8px_16px_rgba(0,0,0,0.04)] hover:border-[#D8D8D6] hover:-translate-y-[2px] transition-all duration-200 animate-slide-up"
      style={{ animationDelay: `${index * 50}ms` }}
    >
      {/* Circle step number */}
      <div className="flex justify-between items-center mb-4">
        <div className="flex items-center justify-center w-7 h-7 rounded-full border border-[#E8E8E6] text-xs font-semibold text-[#8A8A88] bg-white group-hover:border-[#0F2B5B] group-hover:text-[#0F2B5B] transition-colors">
          {step.number}
        </div>
      </div>
      
      {/* Icon */}
      <div className="mb-3 transition-transform duration-200 group-hover:scale-105">
        {step.icon}
      </div>
      
      {/* Content */}
      <h3 className="text-sm font-semibold text-[#1A1A1A] mb-1.5">
        {step.title}
      </h3>
      
      <p className="text-xs text-[#6B6B66] leading-relaxed line-clamp-2">
        {step.description}
      </p>
    </div>
  );
}
