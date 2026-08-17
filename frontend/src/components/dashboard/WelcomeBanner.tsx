type WelcomeBannerProps = {
  userName?: string;
};

export default function WelcomeBanner({
  userName = "there",
}: WelcomeBannerProps) {
  return (
    <section className="mb-8">
      <div>
        <h1 className="text-3xl font-semibold tracking-tight text-foreground sm:text-4xl">
          Welcome back, {userName}
        </h1>

        <p className="mt-2 text-base text-muted-foreground">
          Here's what's happening with your ML systems today.
        </p>
      </div>
    </section>
  );
}
