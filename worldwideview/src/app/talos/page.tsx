import { AppShell } from "@/components/layout/AppShell";

/**
 * Renders WorldWideView as the embedded Talos geospatial viewport.
 *
 * @returns The Talos-skinned WorldWideView application shell without demo chrome.
 */
export default function TalosWorldViewPage() {
  return (
    <div className="page-root page-root--talos page-root--talos-embed">
      <AppShell mode="talos" />
    </div>
  );
}
