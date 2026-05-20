import { NextResponse } from "next/server";

interface CachedGeocode {
    data: unknown;
    expiresAt: number;
}

const cache = new Map<string, CachedGeocode>();
const TTL_MS = 24 * 60 * 60 * 1000;

function toFiniteNumber(value: unknown): number | null {
    const parsed = typeof value === "number" ? value : Number(value);
    return Number.isFinite(parsed) ? parsed : null;
}

function zoomDistanceFromBoundingBox(raw: unknown): number {
    if (!Array.isArray(raw) || raw.length < 4) return 850000;

    const south = toFiniteNumber(raw[0]);
    const north = toFiniteNumber(raw[1]);
    const west = toFiniteNumber(raw[2]);
    const east = toFiniteNumber(raw[3]);
    if (south === null || north === null || west === null || east === null) return 850000;

    const spanDegrees = Math.max(Math.abs(north - south), Math.abs(east - west));
    if (!Number.isFinite(spanDegrees) || spanDegrees <= 0) return 850000;

    return Math.max(50000, Math.min(9000000, spanDegrees * 111000 * 4.5));
}

export async function GET(request: Request) {
    const { searchParams } = new URL(request.url);
    const query = searchParams.get("query")?.trim();

    if (!query) {
        return NextResponse.json({ error: "query is required" }, { status: 400 });
    }

    const cacheKey = query.toLowerCase();
    const cached = cache.get(cacheKey);
    if (cached && Date.now() < cached.expiresAt) {
        return NextResponse.json(cached.data);
    }

    try {
        const url = new URL("https://nominatim.openstreetmap.org/search");
        url.searchParams.set("q", query);
        url.searchParams.set("format", "jsonv2");
        url.searchParams.set("limit", "1");
        url.searchParams.set("addressdetails", "1");

        const response = await fetch(url, {
            headers: {
                "Accept": "application/json",
                "Accept-Language": "id,en;q=0.8",
                "User-Agent": "WorldWideView-Talos/1.0",
            },
        });

        if (!response.ok) {
            return NextResponse.json({ error: "WorldWideView geocoder failed" }, { status: 502 });
        }

        const data = await response.json();
        const first = Array.isArray(data) ? data[0] : null;
        if (!first) {
            return NextResponse.json({ error: "Location not found" }, { status: 404 });
        }

        const lat = toFiniteNumber(first.lat);
        const lon = toFiniteNumber(first.lon);
        if (lat === null || lon === null || lat < -90 || lat > 90 || lon < -180 || lon > 180) {
            return NextResponse.json({ error: "Geocoder returned invalid coordinates" }, { status: 502 });
        }

        const result = {
            query,
            label: first.name || first.display_name || query,
            displayName: first.display_name || first.name || query,
            lat,
            lon,
            distance: zoomDistanceFromBoundingBox(first.boundingbox),
            maxPitch: -45,
            source: "openstreetmap",
        };

        cache.set(cacheKey, { data: result, expiresAt: Date.now() + TTL_MS });
        return NextResponse.json(result);
    } catch (error) {
        console.error("[talos/geocode] Error:", error);
        return NextResponse.json({ error: "Internal geocode error" }, { status: 500 });
    }
}
