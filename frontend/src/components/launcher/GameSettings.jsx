import TeamSettings from "./TeamSettings";
import TestSettings from "./TestSettings";
import { translateSide, useI18n } from "../../i18n.jsx";

const GameSettings = ({ teams, game, setGame }) => {
  const { t } = useI18n();

  return (
    <div className="flex flex-col items-center gap-2">
      <div
        className={`flex ${
          game.sideMapping === "homeDefendsRightGoal" ? "flex-row-reverse" : "flex-row"
        } gap-6`}
      >
        {[
          ["home", "away"],
          ["away", "home"],
        ].map(([side, other]) => {
          return (
            <div className="flex flex-col items-center gap-2" key={side}>
              <div className="flex flex-row items-center gap-2">
                <label htmlFor={`kick-off-${side}`}>
                  {t("launcher.kickOffFor", { side: translateSide(t, side) })}
                </label>
                <input
                  type="radio"
                  checked={game.kickOffSide === side}
                  id={`kick-off-${side}`}
                  value={side}
                  onChange={(e) => {
                    setGame({ ...game, kickOffSide: e.target.value });
                  }}
                />
              </div>
              <TeamSettings
                teams={teams}
                team={game.teams[side]}
                setTeam={(team) =>
                  setGame({
                    ...game,
                    teams: { ...game.teams, [side]: team },
                  })
                }
                isTeamLegal={game.teams.home.number != game.teams.away.number}
                isFieldPlayerColorLegal={
                  game.teams[side].fieldPlayerColor != game.teams[other].goalkeeperColor &&
                  game.teams.home.fieldPlayerColor != game.teams.away.fieldPlayerColor
                }
                isGoalkeeperColorLegal={
                  game.teams[side].goalkeeperColor != game.teams[other].fieldPlayerColor
                }
              />
            </div>
          );
        })}
      </div>
      <div className="flex flex-row items-center gap-2">
        <label htmlFor="mirror">{t("launcher.mirror")}</label>
        <input
          type="checkbox"
          checked={game.sideMapping === "homeDefendsRightGoal"}
          id="mirror"
          onChange={(e) =>
            setGame({
              ...game,
              sideMapping: e.target.checked ? "homeDefendsRightGoal" : "homeDefendsLeftGoal",
            })
          }
        />
      </div>
      <TestSettings test={game.test} setTest={(test) => setGame({ ...game, test: test })} />
    </div>
  );
};

export default GameSettings;
