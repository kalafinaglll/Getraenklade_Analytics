import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import HomePage from "./page";

describe("demo page", () => {
  it("shows upload entry point", () => {
    render(<HomePage />);
    expect(screen.getByText("数据上传")).toBeDefined();
  });
});
