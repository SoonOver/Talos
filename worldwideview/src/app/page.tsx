import { AppShell } from "@/components/layout/AppShell";
import { DemoAdStrip } from "@/components/ads/DemoAdStrip";

/**
 * Renders the primary WorldWideView application using the Talos visual skin.
 *
 * @returns The root geospatial intelligence UI.
 */
export default function Home() {
  return (
    <div className="page-root page-root--talos">
      <AppShell mode="talos" />
      <DemoAdStrip />
    </div>
  );
}
