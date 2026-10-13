import type { Metadata } from "next";
import Studio from "@/studio/Studio";

export const metadata: Metadata = {
  title: "Studio",
  description: "Ask questions about your document and see the exact passages every answer came from.",
};

export default function StudioPage() {
  return <Studio />;
}
