import { useEffect, useState } from "react";
import CompetitionSettings from "./launcher/CompetitionSettings";
import GameSettings from "./launcher/GameSettings";
import NetworkSettings from "./launcher/NetworkSettings";
import WindowSettings from "./launcher/WindowSettings";
import LanguageSwitcher from "./LanguageSwitcher";
import { getLaunchData, launch } from "../api";
import { useI18n } from "../i18n.jsx";

const Launcher = ({ setLaunched }) => {
  const { t } = useI18n();
  const [competitions, setCompetitions] = useState(null);
  const [launchSettings, setLaunchSettings] = useState(null);
  const [networkInterfaces, setNetworkInterfaces] = useState(null);
  const [teams, setTeams] = useState(null);

  const launchSettingsAreLegal =
    launchSettings != null &&
    launchSettings.game.teams.home.number != launchSettings.game.teams.away.number &&
    launchSettings.game.teams.home.fieldPlayerColor !=
      launchSettings.game.teams.away.fieldPlayerColor &&
    launchSettings.game.teams.home.fieldPlayerColor !=
      launchSettings.game.teams.away.goalkeeperColor &&
    launchSettings.game.teams.away.fieldPlayerColor !=
      launchSettings.game.teams.home.goalkeeperColor;

  useEffect(() => {
    getLaunchData().then((data) => {
      setCompetitions(data.competitions);
      setLaunchSettings(data.defaultSettings);
      setNetworkInterfaces(data.networkInterfaces);
      setTeams(data.teams);
    });
  }, []);

  if (
    competitions != null &&
    launchSettings != null &&
    networkInterfaces != null &&
    teams != null
  ) {
    const setCompetition = (competition) => {
      const INVISIBLES_NUMBER = 0;
      const defaultTeam = teams.find((team) => team.number === INVISIBLES_NUMBER); // Assuming that the Invisibles are part of every competition.
      setLaunchSettings({
        ...launchSettings,
        competition: competition,
        game: {
          ...launchSettings.game,
          teams: {
            home: {
              number: defaultTeam.number,
              fieldPlayerColor: defaultTeam.fieldPlayerColors[0],
              goalkeeperColor: defaultTeam.goalkeeperColors[0],
            },
            away: {
              number: defaultTeam.number,
              fieldPlayerColor: defaultTeam.fieldPlayerColors[1],
              goalkeeperColor: defaultTeam.goalkeeperColors[1],
            },
          },
        },
      });
    };
    const thisCompetition = competitions.find(
      (competition) => competition.id === launchSettings.competition.id
    );
    const teamsInThisCompetition = teams.filter((team) =>
      thisCompetition.teams.includes(team.number)
    );
    return (
      <div className="flex flex-col items-center p-4 gap-2">
        <div className="w-full flex justify-end">
          <LanguageSwitcher />
        </div>
        <CompetitionSettings
          competitions={competitions}
          competition={launchSettings.competition}
          setCompetition={setCompetition}
        />
        <GameSettings
          teams={teamsInThisCompetition}
          game={launchSettings.game}
          setGame={(game) => setLaunchSettings({ ...launchSettings, game: game })}
        />
        <WindowSettings
          window={launchSettings.window}
          setWindow={(window) => setLaunchSettings({ ...launchSettings, window: window })}
        />
        <NetworkSettings
          interfaces={networkInterfaces}
          network={launchSettings.network}
          setNetwork={(network) => setLaunchSettings({ ...launchSettings, network: network })}
        />
        <button
          className="px-8 py-2 rounded-md border border-black disabled:bg-slate-400"
          disabled={!launchSettingsAreLegal}
          onClick={() => launch(launchSettings).then(() => setLaunched(true))}
        >
          {t("launcher.start")}
        </button>
      </div>
    );
  } else {
    return <></>;
  }
};

export default Launcher;
