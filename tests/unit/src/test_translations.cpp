#include "es-test.hpp"

#include "../../../source/Command.h"
#include "../../../source/Files.h"
#include "../../../source/Translations.h"
#include "../../../source/text/Format.h"

#include <filesystem>
#include <string>
#include <SDL2/SDL.h>

using namespace std;

namespace {
	class JapaneseSession {
	public:
		JapaneseSession()
		{
			const auto root = filesystem::path(__FILE__).parent_path().parent_path().parent_path().parent_path();
			const auto config = root / "build/localization-test-config";
			filesystem::create_directories(config);
			const string resourcePath = root.string();
			const string configPath = config.string();
			const char *args[] = {"endless-sky-tests", "--resources", resourcePath.c_str(),
				"--config", configPath.c_str(), nullptr};
			Files::Init(args);
			Translations::Init();
			Translations::Set("Ja");
		}
		~JapaneseSession() { Translations::Set("en"); }
	};
}

TEST_CASE("Localized templates preserve player names and change keybindings", "[translations]")
{
	JapaneseSession session;
	const string source = "\t\"I'm looking forward to traveling with you, Captain <last>,\" says James.";
	const string name = "Literal {1} Testing";
	const string translated = Translations::Format(source, {{"<last>", name}});
	CHECK(translated != Format::Replace(source, {{"<last>", name}}));
	CHECK(translated.find(name) != string::npos);
	CHECK(translated.find("<last>") == string::npos);
	CHECK(translated.front() == '\t');

	const int oldKey = SDL_GetKeyFromName(Command::LAND.KeyName().c_str());
	struct RestoreKey {
		int key;
		~RestoreKey() { Command::SetKey(Command::LAND, key); }
	} restore{oldKey};
	const string help = "When you reach a new system, you can press <Land on planet / station> "
		"to land on any inhabited planets that are there.";
	for(int key : {SDLK_l, SDLK_F8})
	{
		Command::SetKey(Command::LAND, key);
		const string localized = Translations::Get(help);
		REQUIRE(localized != help);
		const string displayed = Command::ReplaceNamesWithKeys(localized);
		CHECK(displayed.find('"' + Command::LAND.KeyName() + '"') != string::npos);
		CHECK(displayed.find("<Land on planet / station>") == string::npos);
		CHECK(displayed.find('\t') == string::npos);
	}
}

TEST_CASE("Japanese quantities and ship prompts use complete templates", "[translations]")
{
	JapaneseSession session;
	CHECK(Format::CreditString(480000, false) == "480,000" + Translations::Get(" credits"));
	CHECK(Format::CreditString(1) == "1" + Translations::Get(" credits"));
	CHECK(Format::MassString(15) == "15" + Translations::Get(" tons"));
	CHECK(Format::SimplePluralization(1, "bunk").find("bunk") == string::npos);
	CHECK(Format::SimplePluralization(2, "bunk").find("bunk") == string::npos);
	const string prompt = "Enter a name for your brand new <model>! (Or leave it blank to use a randomly chosen name.)";
	const string displayed = Translations::Format(prompt, {{"<model>", "Literal {1} Sparrow"}});
	CHECK(displayed.find("Enter a name") == string::npos);
	CHECK(displayed.find("Literal {1} Sparrow") != string::npos);
	CHECK(displayed.find("<model>") == string::npos);
	CHECK(Translations::Get("Space_port") != "Space_port");
	CHECK(Translations::Get("Local Map") != "Local Map");
	CHECK(Translations::Get("Missions available here:") != "Missions available here:");
	CHECK(Translations::Get("player:") != "player:");
	CHECK(Translations::Get("Power") != "Power");
	Translations::Set("en");
	CHECK(Format::CreditString(480000, false) == "480,000 credits");
	CHECK(Format::CreditString(1) == "1 credit");
	CHECK(Format::MassString(15) == "15 tons");
	CHECK(Translations::Format("Missing <value>", {{"<value>", "Literal {1}"}}) == "Missing Literal {1}");
}
