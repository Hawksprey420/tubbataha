"use client";

import { useState } from "react";

import type { OrchestrationRequest, OrchestrationResponse } from "@/lib/orchestrator/types";

export interface ChatTurn {
  id: string;
  role: "user" | "assistant";
  text: string;
  suggestions?: string[];
  error?: string;
  timestamp: string;
}

let turnCounter = 0;
function nextId() {
  turnCounter += 1;
  return `turn-${turnCounter}`;
}

export function useOrchestrateChat() {
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [sending, setSending] = useState(false);

  async function send(message: string) {
    const trimmed = message.trim();
    if (!trimmed || sending) return;

    setTurns((prev) => [
      ...prev,
      { id: nextId(), role: "user", text: trimmed, timestamp: new Date().toISOString() },
    ]);
    setSending(true);

    try {
      const body: OrchestrationRequest = { message: trimmed };
      const res = await fetch("/api/orchestrate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const json = await res.json();
      if (!res.ok) {
        throw new Error(typeof json?.error === "string" ? json.error : "Something went wrong reaching Mynah.");
      }
      const result = json as OrchestrationResponse;

      setTurns((prev) => [
        ...prev,
        {
          id: nextId(),
          role: "assistant",
          text: result.response.message,
          suggestions: result.response.suggestions,
          timestamp: result.response.timestamp,
        },
      ]);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Something went wrong reaching Mynah.";
      setTurns((prev) => [
        ...prev,
        { id: nextId(), role: "assistant", text: message, error: message, timestamp: new Date().toISOString() },
      ]);
    } finally {
      setSending(false);
    }
  }

  return { turns, sending, send };
}
