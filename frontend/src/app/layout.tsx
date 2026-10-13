import type { Metadata, Viewport } from "next";
import { Bricolage_Grotesque, Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const bricolage = Bricolage_Grotesque({
  variable: "--font-bricolage",
  subsets: ["latin"],
  axes: ["opsz"],
});

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

const siteUrl = process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "Algorithmic RAG Engine — Ask your documents anything",
    template: "%s · Algorithmic RAG Engine",
  },
  description:
    "A retrieval-augmented generation engine built from scratch: it slices your document, fingerprints its meaning, finds the closest passages with NumPy cosine similarity and answers with sources.",
  keywords: [
    "RAG",
    "retrieval augmented generation",
    "semantic search",
    "cosine similarity",
    "sentence-transformers",
    "Gemini",
    "FastAPI",
    "NumPy",
  ],
  openGraph: {
    type: "website",
    title: "Algorithmic RAG Engine — Ask your documents anything",
    description:
      "Answers from your own document, with receipts. Every step built from scratch: no LangChain, no vector database.",
    siteName: "Algorithmic RAG Engine",
  },
  twitter: {
    card: "summary_large_image",
    title: "Algorithmic RAG Engine",
    description: "Ask your documents anything, and see exactly where every answer came from.",
  },
};

export const viewport: Viewport = {
  themeColor: "#f4f1ea",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${bricolage.variable} ${geistSans.variable} ${geistMono.variable}`}>
      <body className="antialiased">{children}</body>
    </html>
  );
}
