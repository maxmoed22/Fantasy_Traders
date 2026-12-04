"use client";

import { useEffect, useState } from "react";
import { formatEasternTime } from "../lib/time";

type HealthStatusValue = "checking" | "online" | "offline";

export default function HealthStatus() {
    const [status, setStatus] = useState<HealthStatusValue>("checking");
    const [lastCheckedAt, setLastCheckedAt] = useState<string | null>(null);

    useEffect(() => {
        async function checkHealth() {
            try {
                const response = await fetch("http://127.0.0.1:8000/health", {
                    cache: "no-store",
                });

                if (!response.ok) {
                    throw new Error("Health check failed");
                }
                const data: { status: string } = await response.json();
                setStatus(data.status === "ok" ? "online" : "offline");
            } catch {
                setStatus("offline");
            }
            finally {
                setLastCheckedAt(new Date().toISOString());
            }
        }

        void checkHealth();
    }, []);

    return (
        <p aria-live="polite">
            API status: <strong>{status}</strong>
            {lastCheckedAt && (
                <span> (Last checked: {formatEasternTime(lastCheckedAt)})</span>
            )}
        </p>
    );
}