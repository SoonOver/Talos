"use client";

import { useEffect } from "react";
import { dataBus } from "@/core/data/DataBus";

export interface TalosFlyPayload {
    /** Target latitude in WGS84 degrees. */
    lat: number;
    /** Target longitude in WGS84 degrees. */
    lon: number;
    /** Target altitude in meters above the ellipsoid. */
    alt?: number;
    /** Camera distance from the target in meters. */
    distance?: number;
    /** Maximum camera pitch in degrees. */
    maxPitch?: number;
    /** Optional camera heading in degrees. */
    heading?: number;
    /** Optional human-readable target label. */
    label?: string;
    /** Optional Talos location key. */
    key?: string;
}

export interface TalosSearchPayload {
    /** Free-form place query resolved by WorldWideView's map geocoder. */
    query: string;
    /** Optional Talos-side request id. */
    requestId?: string;
}

/**
 * Returns true when a value is a plain object-like record.
 *
 * @param value - Unknown value received from postMessage.
 * @returns Whether the value can be safely read by string keys.
 */
function isRecord(value: unknown): value is Record<string, unknown> {
    return typeof value === "object" && value !== null;
}

/**
 * Reads a finite number from a direct numeric value or numeric string.
 *
 * @param value - Unknown message field.
 * @returns A finite number, or null when parsing fails.
 */
function readFiniteNumber(value: unknown): number | null {
    if (typeof value === "number" && Number.isFinite(value)) return value;
    if (typeof value !== "string" || value.trim() === "") return null;
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : null;
}

/**
 * Extracts a validated Talos fly-to payload from a postMessage body.
 *
 * @param data - Unknown postMessage data.
 * @returns A camera payload when the message matches the Talos bridge contract.
 */
export function parseTalosFlyMessage(data: unknown): TalosFlyPayload | null {
    if (!isRecord(data) || data.source !== "talos" || data.type !== "talos:fly-to") return null;
    if (!isRecord(data.payload)) return null;

    const lat = readFiniteNumber(data.payload.lat);
    const lon = readFiniteNumber(data.payload.lon);
    if (lat === null || lon === null) return null;
    if (lat < -90 || lat > 90 || lon < -180 || lon > 180) return null;

    const alt = readFiniteNumber(data.payload.alt);
    const distance = readFiniteNumber(data.payload.distance);
    const maxPitch = readFiniteNumber(data.payload.maxPitch);
    const heading = readFiniteNumber(data.payload.heading);

    return {
        lat,
        lon,
        alt: alt ?? 0,
        ...(distance !== null ? { distance } : {}),
        ...(maxPitch !== null ? { maxPitch } : {}),
        ...(heading !== null ? { heading } : {}),
        ...(typeof data.payload.label === "string" ? { label: data.payload.label } : {}),
        ...(typeof data.payload.key === "string" ? { key: data.payload.key } : {}),
    };
}

/**
 * Extracts a validated free-form Talos map search request.
 *
 * @param data - Unknown postMessage data.
 * @returns A search payload when the message matches the Talos bridge contract.
 */
export function parseTalosSearchMessage(data: unknown): TalosSearchPayload | null {
    if (!isRecord(data) || data.source !== "talos" || data.type !== "talos:search-location") return null;
    if (!isRecord(data.payload) || typeof data.payload.query !== "string") return null;

    const query = data.payload.query.trim();
    if (query.length < 2 || query.length > 200) return null;

    return {
        query,
        ...(typeof data.payload.requestId === "string" ? { requestId: data.payload.requestId } : {}),
    };
}

async function geocodeTalosQuery(query: string): Promise<TalosFlyPayload & { source?: string }> {
    const res = await fetch(`/api/talos/geocode?query=${encodeURIComponent(query)}`);
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
        throw new Error(typeof data.error === "string" ? data.error : "WorldWideView geocode failed");
    }

    const lat = readFiniteNumber(data.lat);
    const lon = readFiniteNumber(data.lon);
    if (lat === null || lon === null || lat < -90 || lat > 90 || lon < -180 || lon > 180) {
        throw new Error("WorldWideView geocode returned invalid coordinates");
    }

    const distance = readFiniteNumber(data.distance);
    const maxPitch = readFiniteNumber(data.maxPitch);

    return {
        lat,
        lon,
        alt: 0,
        distance: distance ?? 850000,
        maxPitch: maxPitch ?? -45,
        label: typeof data.label === "string" ? data.label : query,
        key: query,
        source: typeof data.source === "string" ? data.source : undefined,
    };
}

function emitCameraGoTo(payload: TalosFlyPayload) {
    dataBus.emit("cameraGoTo", {
        lat: payload.lat,
        lon: payload.lon,
        alt: payload.alt ?? 0,
        distance: payload.distance ?? 850000,
        maxPitch: payload.maxPitch ?? -45,
        heading: payload.heading,
    });
}

function postToTalos(event: MessageEvent<unknown>, type: string, payload: Record<string, unknown>) {
    if (!window.parent || window.parent === window) return;
    const targetOrigin = event.origin && event.origin !== "null" ? event.origin : "*";
    window.parent.postMessage(
        {
            source: "worldwideview",
            type,
            payload,
        },
        targetOrigin
    );
}

/**
 * Bridges Talos iframe postMessage commands onto the WorldWideView data bus.
 *
 * @returns No visible UI; the component only subscribes to browser messages.
 */
export function TalosBridge() {
    useEffect(() => {
        const handleMessage = async (event: MessageEvent<unknown>) => {
            const payload = parseTalosFlyMessage(event.data);
            if (payload) {
                emitCameraGoTo(payload);
                postToTalos(event, "talos:fly-to:ack", {
                    key: payload.key,
                    label: payload.label,
                    lat: payload.lat,
                    lon: payload.lon,
                });
                return;
            }

            const search = parseTalosSearchMessage(event.data);
            if (!search) return;

            try {
                const resolved = await geocodeTalosQuery(search.query);
                emitCameraGoTo(resolved);
                postToTalos(event, "talos:search-location:ack", {
                    requestId: search.requestId,
                    query: search.query,
                    key: resolved.key,
                    label: resolved.label,
                    lat: resolved.lat,
                    lon: resolved.lon,
                    source: resolved.source,
                });
            } catch (error) {
                postToTalos(event, "talos:search-location:error", {
                    requestId: search.requestId,
                    query: search.query,
                    error: error instanceof Error ? error.message : "WorldWideView search failed",
                });
            }
        };

        window.addEventListener("message", handleMessage);
        return () => window.removeEventListener("message", handleMessage);
    }, []);

    return null;
}
