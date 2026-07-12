"use client";

import { useEffect } from "react";

import { useAuth } from "@clerk/nextjs";

import { setApiTokenGetter } from "@/lib/api";

/**
 * Mounted once inside <ClerkProvider> (see src/app/layout.tsx). Registers
 * Clerk's getToken() with the plain-module Tandikan API client so every
 * api.get/post/... call automatically carries a fresh Bearer token, without
 * lib/api.ts needing to be a hook itself.
 */
export function ApiAuthBridge() {
  const { getToken, isSignedIn } = useAuth();

  useEffect(() => {
    setApiTokenGetter(isSignedIn ? () => getToken() : null);
    return () => setApiTokenGetter(null);
  }, [getToken, isSignedIn]);

  return null;
}
