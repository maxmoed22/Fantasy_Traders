"use client";

import { useEffect, useState } from "react";

type HealthStatusValue = "checking" | "online" | "offline";

export default function HealthStatus() {
    const [status, setStatus] = useState<HealthStatusValue>("checking");

    useEffect(() => {
        async function checkHealth() {
            try {
                const response = await fetch("http://127.0.0.1:8000/health", {
                    cache: "no-store",
                });

                if (!response.ok) {
                    throw new Error("Heath check failed");
                }
                const data: { status: string } = await response.json();
                setStatus(data.status === "ok" ? "online" : "offline");
            } catch {
                setStatus("offline");
            }
        }

        void checkHealth();
    }, []);

    return (
        <p aria-live="polite">
            API status: <strong>{status}</strong>
        </p>
    );
}