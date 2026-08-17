type WelcomeBannerProps = {
  userName?: string;
};

export default function WelcomeBanner({
  userName = "there",
}: WelcomeBannerProps) {
  return (
    <section className="mb-8">
      <div>
        <h1 className="text-4xl font-bold tracking-tight text-slate-900">
          Welcome back, {userName}
        </h1>

        <p className="mt-2 text-base text-slate-500">
          Here's what's happening with your ML systems today.
        </p>
      </div>
    </section>
  );
}