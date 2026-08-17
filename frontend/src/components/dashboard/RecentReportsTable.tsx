import {
  Card,
  CardHeader,
  CardTitle,
  CardContent,
} from "@/components/ui/card";

const reports = [
  {
    batch: "Batch-145",
    score: "0.32",
    severity: "Critical",
    time: "2 mins ago",
  },
  {
    batch: "Batch-144",
    score: "0.18",
    severity: "Moderate",
    time: "1 hour ago",
  },
  {
    batch: "Batch-143",
    score: "0.05",
    severity: "Stable",
    time: "Yesterday",
  },
];

export default function RecentReportsTable() {
  return (
    <Card className="border-slate-200 shadow-sm">
      <CardHeader>
        <CardTitle>Recent Drift Reports</CardTitle>
      </CardHeader>

      <CardContent>

        <table className="w-full text-sm">

          <thead className="border-b">

            <tr className="text-left text-slate-500">

              <th className="pb-3">Batch</th>

              <th className="pb-3">Drift Score</th>

              <th className="pb-3">Severity</th>

              <th className="pb-3">Generated</th>

            </tr>

          </thead>

          <tbody>

            {reports.map((report) => (

              <tr
                key={report.batch}
                className="border-b"
              >

                <td className="py-4 font-medium">
                  {report.batch}
                </td>

                <td>{report.score}</td>

                <td>{report.severity}</td>

                <td>{report.time}</td>

              </tr>

            ))}

          </tbody>

        </table>

      </CardContent>

    </Card>
  );
}