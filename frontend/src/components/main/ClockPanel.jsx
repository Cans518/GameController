import ActionButton from "./ActionButton";
import * as actions from "../../actions.js";
import { formatMMSS } from "../../utils.js";
import { useI18n } from "../../i18n.jsx";

const getPhaseDescription = (game, t) => {
  switch (game.phase) {
    case "firstHalf":
      return game.state === "finished" ? t("clock.phase.halfTimeBreak") : t("clock.phase.firstHalf");
    case "secondHalf":
      return game.state === "initial" ? t("clock.phase.halfTimeBreak") : t("clock.phase.secondHalf");
    case "firstExtraHalf":
      return game.state === "finished" ? t("clock.phase.extraTime") : t("clock.phase.firstExtraHalf");
    case "secondExtraHalf":
      return game.state === "initial" ? t("clock.phase.extraTime") : t("clock.phase.secondExtraHalf");
    case "penaltyShootout":
      return t("clock.phase.penaltyShootout");
  }
  return "";
};

const getStateDescription = (game, t) => {
  switch (game.state) {
    case "timeout":
      return t("clock.state.timeout");
    case "initial":
      return t("clock.state.initial");
    case "finished":
      return t("clock.state.finished");
  }
  let prefix = {
    noSetPlay: "",
    kickOff: t("clock.setPlay.kickOff"),
    directFreeKick: t("clock.setPlay.directFreeKick"),
    indirectFreeKick: t("clock.setPlay.indirectFreeKick"),
    penaltyKick: t("clock.setPlay.penaltyKick"),
    throwIn: t("clock.setPlay.throwIn"),
    goalKick: t("clock.setPlay.goalKick"),
    cornerKick: t("clock.setPlay.cornerKick"),
  }[game.setPlay];
  let state = "";
  if (game.state === "ready") {
    state = ` ${t("clock.state.ready")}`;
  } else if (game.state === "set") {
    state = ` ${t("clock.state.set")}`;
  } else if (prefix === "") {
    state = t("clock.state.playing");
  }
  return prefix + state;
};

const ClockPanel = ({ game, legalGameActions }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-col items-center">
      <p className="h-6">{getPhaseDescription(game, t)}</p>
      <div className="relative">
        <p
          className={`tabular-nums text-8xl font-medium ${
            game.primaryTimer.started
              ? game.primaryTimer.started.remaining[0] < 10
                ? "animate-flash-text"
                : ""
              : "invisible"
          }`}
        >
          {formatMMSS(game.primaryTimer)}
        </p>
        <div
          className={`absolute top-7 -right-8 ${
            game.phase === "penaltyShootout" ? "invisible" : ""
          }`}
        >
          <ActionButton
            action={{ type: "addExtraTime", args: null }}
            legal={legalGameActions[actions.ADD_EXTRA_TIME]}
            label="+"
          />
        </div>
      </div>
      <p className="h-6">{getStateDescription(game, t)}</p>
      <p className={`tabular-nums text-2xl ${game.secondaryTimer.started ? "" : "invisible"}`}>
        {formatMMSS(game.secondaryTimer)}
      </p>
    </div>
  );
};

export default ClockPanel;
