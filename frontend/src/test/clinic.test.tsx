import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import Clinic from "@/pages/Clinic";

const diagnosis = {
  prediction: { class_name: "Tomato_Target_Spot", crop: "Tomato", condition: "Target Spot", confidence: 0.87 },
  alternatives: [{ class_name: "Corn_Blight", crop: "Corn", condition: "Blight", confidence: 0.05 }],
  is_healthy: false,
  is_uncertain: false,
  remedy: null,
};

beforeEach(() => {
  URL.createObjectURL = vi.fn(() => "blob:leaf");
  URL.revokeObjectURL = vi.fn();
});
afterEach(() => vi.unstubAllGlobals());

const analyze = (response: Response) => {
  const fetchMock = vi.fn().mockResolvedValue(response);
  vi.stubGlobal("fetch", fetchMock);
  const { container } = render(<Clinic />);
  fireEvent.change(container.querySelector('input[type="file"]')!, {
    target: { files: [new File(["x"], "leaf.jpg", { type: "image/jpeg" })] },
  });
  fireEvent.click(screen.getByText("Analyze Specimen"));
  return fetchMock;
};

it("shows the backend's prediction and admits when no remedy exists", async () => {
  const fetchMock = analyze(Response.json(diagnosis));
  expect(await screen.findByText("Target Spot")).toBeInTheDocument();
  expect(screen.getByText("87%")).toBeInTheDocument();
  expect(screen.getByText(/not available yet/)).toBeInTheDocument();
  expect(fetchMock.mock.calls[0][0]).toBe("/api/disease/predict");
});

it("shows the backend's error message", async () => {
  analyze(Response.json({ detail: "The file is not a readable image." }, { status: 400 }));
  expect(await screen.findByRole("alert")).toHaveTextContent("The file is not a readable image.");
});
