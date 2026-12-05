"use client";

import { useEffect, useState } from "react";
import { formatEasternTime } from "../lib/time";

type SampleQuote = {
    market_id: string;
    event_name: string;
    outcome: string;
    price: number;
    observed_at: string;
};

export default function SampleQuoteCard() {
    const [quote, setQuote] = useState<SampleQuote | null>(null);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        async function loadQuote() {
            try {
                const response = await fetch(
                    "http://127.0.0.1:8000/sports/quotes/sample",
                    { cache: "no-store" },
                );

                if (!response.ok) {
                    throw new Error("Could not load the sample quote");
                }

                const data: SampleQuote = await response.json();
                setQuote(data);
            } catch {
                setError("Could not load the synthetic sample quote. Is the API running?");
            }
        }

        void loadQuote();
    }, []);

    if (error) {
        return <p role="alert">{error}</p>;
    }

    if (!quote) {
        return <p>Loading synthetic quote...</p>;
    }

    return (
        <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-amber-700 dark:text-amber-300">
            Synthetic sample - not live data
            </p>
            <p>Market ID: {quote.market_id}</p>
            <p>Event Name: {quote.event_name}</p>
            <p>Outcome: {quote.outcome}</p>
            <p>Price: {Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(quote.price)}</p>
            <p>Observed At: {formatEasternTime(quote.observed_at)}</p>
        </div>
    );
}