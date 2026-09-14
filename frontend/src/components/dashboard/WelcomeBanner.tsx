type WelcomeBannerProps = {
  userName?: string;
};

export default function WelcomeBanner({
  userName = "there",
}: WelcomeBannerProps) {
  return (
    <section>
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-foreground sm:text-3xl">
          Welcome back, {userName}
        </h1>

        <p className="mt-1.5 text-sm text-muted-foreground">
          Here's what's happening with your ML systems today.
        </p>
      </div>
    </section>
  );
}
