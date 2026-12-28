export const metadata = {
  title: "冷链巡检工单台",
  description: "冷链运输巡检工单的看板与接口（Next.js App Router 全栈）",
};

export default function RootLayout({ children }) {
  return (
    <html lang="zh-CN">
      <body style={{ margin: 0 }}>{children}</body>
    </html>
  );
}
