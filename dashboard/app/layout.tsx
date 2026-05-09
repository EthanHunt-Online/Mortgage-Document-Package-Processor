import "./globals.css";

export const metadata = {
  title: "Mortgage Package Processor",
  description: "Human review dashboard for mortgage document package exceptions",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
