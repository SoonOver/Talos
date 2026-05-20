import { describe, expect, it } from "vitest";
import { parseTalosFlyMessage, parseTalosSearchMessage } from "@/components/layout/TalosBridge";

describe("TalosBridge message parser", () => {
    it("accepts a valid fly-to message", () => {
        expect(parseTalosFlyMessage({
            source: "talos",
            type: "talos:fly-to",
            payload: {
                key: "jakarta",
                label: "Jakarta",
                lat: -6.21,
                lon: 106.85,
                distance: "850000",
            },
        })).toMatchObject({
            key: "jakarta",
            label: "Jakarta",
            lat: -6.21,
            lon: 106.85,
            distance: 850000,
        });
    });

    it("rejects malformed coordinates", () => {
        expect(parseTalosFlyMessage({
            source: "talos",
            type: "talos:fly-to",
            payload: {
                lat: 120,
                lon: 106.85,
            },
        })).toBeNull();
    });

    it("accepts a free-form search-location message", () => {
        expect(parseTalosSearchMessage({
            source: "talos",
            type: "talos:search-location",
            payload: {
                query: "Wonogiri",
                requestId: "voice-1",
            },
        })).toEqual({
            query: "Wonogiri",
            requestId: "voice-1",
        });
    });

    it("rejects empty search-location queries", () => {
        expect(parseTalosSearchMessage({
            source: "talos",
            type: "talos:search-location",
            payload: {
                query: " ",
            },
        })).toBeNull();
    });
});
