import { Navbar } from "@/components/layout/Navbar";
import { PlatformCard } from "@/components/widgets/PlatformCard";
import { LinkPlatformForm } from "@/components/widgets/LinkPlatformForm";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { usePlatformHandles } from "@/hooks/usePlatforms";
import { useAuth } from "@/contexts/AuthContext";

export function DashboardPage() {
  const { user } = useAuth();
  const { data: handles, isLoading } = usePlatformHandles();

  return (
    <div className="min-h-screen bg-(--color-bg)">
      <Navbar />

      <main className="max-w-5xl mx-auto px-6 py-8 space-y-8">
        <div>
          <h1 className="text-xl font-semibold">Welcome back, {user?.username}</h1>
          <p className="text-sm text-(--color-text-secondary) mt-1">
            Here's everything synced from your linked platforms.
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Link a platform</CardTitle>
            <CardDescription>
              Connect your competitive programming accounts to start tracking.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <LinkPlatformForm />
          </CardContent>
        </Card>

        <div>
          <h2 className="text-sm font-medium text-(--color-text-secondary) mb-3">
            Your platforms
          </h2>

          {isLoading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {[0, 1].map((i) => (
                <div
                  key={i}
                  className="h-32 rounded-(--radius-card) bg-(--color-surface-raised) animate-pulse"
                />
              ))}
            </div>
          ) : handles && handles.length > 0 ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {handles.map((handle) => (
                <PlatformCard key={handle.id} handle={handle} />
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="py-10 text-center text-(--color-text-secondary)">
                No platforms linked yet. Add one above to start syncing your stats.
              </CardContent>
            </Card>
          )}
        </div>
      </main>
    </div>
  );
}
