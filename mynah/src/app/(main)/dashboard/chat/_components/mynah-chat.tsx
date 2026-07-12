"use client";

import { useState } from "react";

import { AlertCircle, Send, Sparkles } from "lucide-react";

import { Bubble, BubbleContent, BubbleGroup } from "@/components/ui/bubble";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Message,
  MessageContent,
  MessageHeader,
} from "@/components/ui/message";
import {
  MessageScroller,
  MessageScrollerContent,
  MessageScrollerItem,
  MessageScrollerProvider,
  MessageScrollerViewport,
} from "@/components/ui/message-scroller";
import { Spinner } from "@/components/ui/spinner";

import { useOrchestrateChat } from "./use-orchestrate-chat";

export function MynahChat() {
  const { turns, sending, send } = useOrchestrateChat();
  const [input, setInput] = useState("");

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const message = input;
    setInput("");
    void send(message);
  }

  return (
    <div className="flex h-full flex-col gap-3">
      <MessageScrollerProvider>
        <MessageScroller className="min-h-0 flex-1 rounded-lg border bg-background">
          <MessageScrollerViewport>
            <MessageScrollerContent className="p-4">
              {turns.length === 0 && (
                <div className="flex flex-1 flex-col items-center justify-center gap-2 py-16 text-center text-muted-foreground">
                  <Sparkles className="size-6" />
                  <p className="text-sm">
                    Ask Mynah about your enrollment eligibility, balance,
                    curriculum, grades, or classroom updates.
                  </p>
                </div>
              )}
              {turns.map((turn) => (
                <MessageScrollerItem key={turn.id}>
                  <Message align={turn.role === "user" ? "end" : "start"}>
                    <MessageContent>
                      <MessageHeader>
                        {turn.role === "user" ? "You" : "Mynah"}
                      </MessageHeader>
                      <BubbleGroup>
                        <Bubble align={turn.role === "user" ? "end" : "start"}>
                          <BubbleContent
                            className={
                              turn.error
                                ? "border-destructive/50 bg-destructive/10 text-destructive"
                                : undefined
                            }
                          >
                            {turn.error && (
                              <AlertCircle className="mb-1 inline size-3.5" />
                            )}{" "}
                            {turn.text}
                          </BubbleContent>
                        </Bubble>
                      </BubbleGroup>
                      {turn.suggestions && turn.suggestions.length > 0 && (
                        <div className="flex flex-wrap gap-2 px-3">
                          {turn.suggestions.map((s) => (
                            <Button
                              key={s}
                              type="button"
                              variant="outline"
                              size="sm"
                              onClick={() => void send(s)}
                            >
                              {s}
                            </Button>
                          ))}
                        </div>
                      )}
                    </MessageContent>
                  </Message>
                </MessageScrollerItem>
              ))}
              {sending && (
                <MessageScrollerItem>
                  <Message align="start">
                    <MessageContent>
                      <MessageHeader>Mynah</MessageHeader>
                      <BubbleGroup>
                        <Bubble align="start">
                          <BubbleContent className="flex items-center gap-2">
                            <Spinner className="size-3.5" /> Thinking…
                          </BubbleContent>
                        </Bubble>
                      </BubbleGroup>
                    </MessageContent>
                  </Message>
                </MessageScrollerItem>
              )}
            </MessageScrollerContent>
          </MessageScrollerViewport>
        </MessageScroller>
      </MessageScrollerProvider>

      <form onSubmit={handleSubmit} className="flex gap-2">
        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about enrollment, balance, curriculum, grades…"
          disabled={sending}
        />
        <Button type="submit" disabled={sending || !input.trim()} size="icon">
          <Send className="size-4" />
        </Button>
      </form>
    </div>
  );
}
