"use client";

import { useState } from "react";

export default function HomePage() {
  const [file, setFile] = useState<string>("");
  return (
    <main className="shell">
      <p className="eyebrow">BEVERAGE INTELLIGENCE · DEMO MVP</p>
      <h1>咖啡与茶饮经营驾驶舱</h1>
      <p className="intro">
        基础演示：上传数据、检查质量，并逐步查看销售、库存、供应商和建议模块。
      </p>
      <section className="card">
        <h2>数据上传</h2>
        <input
          aria-label="选择数据文件"
          type="file"
          accept=".csv,.xlsx"
          onChange={(event) => setFile(event.target.files?.[0]?.name ?? "")}
        />
        <p>{file ? `已选择：${file}` : "尚未选择文件"}</p>
      </section>
      <div className="grid">
        <section className="card">
          <h2>当前范围</h2>
          <p>事实、估算、预测和建议将在页面中分别标识。</p>
        </section>
        <section className="card">
          <h2>分析状态</h2>
          <p className="status">● 演示数据待加载</p>
        </section>
      </div>
    </main>
  );
}
