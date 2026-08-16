import { render } from "@testing-library/react";
import TraitTrajectoryChart from "../src/components/TraitTrajectoryChart";
import Transcript from "../src/components/Transcript";

const sampleTurns = [
  {
    turn_index: 0,
    user_message: "Hi, cancel my order",
    agent_reply: "Sure, on it.",
    reply_quality: 0.4,
    trait_alphas: {
      impatience: 0.3,
      skepticism: 0.2,
      confusion: 0.1,
      incoherence: 0.1,
    },
  },
  {
    turn_index: 1,
    user_message: "Still waiting -- cancel my order",
    agent_reply: "Confirmed, cancelled and refunded.",
    reply_quality: 1.0,
    trait_alphas: {
      impatience: 0.15,
      skepticism: 0.1,
      confusion: 0.05,
      incoherence: 0.05,
    },
  },
];

test("renders without crashing given a turn list", () => {
  const { container } = render(<TraitTrajectoryChart turns={sampleTurns} />);
  expect(container).toBeTruthy();
});

test("renders an empty state gracefully with no turns", () => {
  const { container } = render(<TraitTrajectoryChart turns={[]} />);
  expect(container).toBeTruthy();
});

test("renders gracefully when a turn has no trait_alphas", () => {
  const { container } = render(
    <TraitTrajectoryChart
      turns={[
        {
          turn_index: 0,
          user_message: "Hi",
          agent_reply: "Hello",
          reply_quality: 0.5,
          trait_alphas: undefined,
        },
      ]}
    />,
  );
  expect(container).toBeTruthy();
});

test("transcript renders gracefully when turn metrics are missing", () => {
  const { container } = render(
    <Transcript
      turns={[
        {
          turn_index: 0,
          user_message: "Hi",
          agent_reply: "Hello",
          reply_quality: undefined,
          trait_alphas: undefined,
        },
      ]}
    />,
  );

  expect(container).toBeTruthy();
});
