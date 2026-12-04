#include "es-test.hpp"
#include "../../../source/DataFile.h"
#include "../../../source/MoCatalog.h"

#include <fstream>
#include <iterator>
#include <regex>
#include <set>
#include <utility>
#include <vector>

using namespace std;

namespace {
	// Build catalogs in both byte orders, without depending on an installed msgfmt.
	string Catalog(const vector<pair<string, string>> &messages, bool bigEndian = false)
	{
		const size_t count = messages.size();
		string bytes(28 + 16 * count, '\0');
		const auto Put = [&](size_t offset, uint32_t value)
		{
			for(int i = 0; i < 4; ++i)
				bytes[offset + i] = static_cast<char>(value >> (8 * (bigEndian ? 3 - i : i)));
		};
		Put(0, 0x950412de);
		Put(8, static_cast<uint32_t>(count));
		Put(12, 28);
		Put(16, static_cast<uint32_t>(28 + 8 * count));
		for(size_t i = 0; i < count; ++i)
			for(size_t table = 0; table < 2; ++table)
			{
				const string &text = table ? messages[i].second : messages[i].first;
				const size_t entry = 28 + 8 * (table * count + i);
				Put(entry, static_cast<uint32_t>(text.size()));
				Put(entry + 4, static_cast<uint32_t>(bytes.size()));
				bytes += text;
				bytes += '\0';
			}
		return bytes;
	}
}

TEST_CASE("Gettext display text lookup", "[translations]")
{
	MoCatalog catalog;
	for(bool bigEndian : {false, true})
	{
		REQUIRE(catalog.Load(Catalog({
			{"", "Content-Type: text/plain; charset=UTF-8\nPlural-Forms: nplurals=2; plural=n != 1;\n"},
			{"second\x04Hello", "Bonjour"},
			{"first\x04Hello", "Salut"},
			{"\tIndented", "\tEn retrait"},
			{"Literal {1}", "Literal {1}"},
			{string("ship\0ships", 10), string("vaisseau\0vaisseaux", 18)}
		}, bigEndian)));
		CHECK(catalog.Translate("") == "");
		CHECK(catalog.Translate("Missing") == "Missing");
		CHECK(catalog.Translate("Hello") == "Bonjour");
		CHECK(catalog.Find("first", "Hello") == "Salut");
		CHECK(catalog.Translate("Hello\n\n\tHello\nMissing\n") == "Bonjour\n\n\tBonjour\nMissing\n");
		CHECK(catalog.Translate("\tIndented\n") == "\tEn retrait\n");
		CHECK(catalog.Translate("Literal {1}") == "Literal {1}");
		CHECK(catalog.FindPlural("ship", "ships", 1) == "vaisseau");
		CHECK(catalog.FindPlural("ship", "ships", 2) == "vaisseaux");
		CHECK(catalog.Header("Content-Type") == "text/plain; charset=UTF-8");
	}
	CHECK_FALSE(catalog.Load("truncated"));
	CHECK(catalog.Translate("Hello") == "Hello");
}

TEST_CASE("Japanese tutorial source paragraphs resolve before substitution", "[translations]")
{
	const auto root = filesystem::path(__FILE__).parent_path().parent_path().parent_path().parent_path();
	ifstream in(root / "languages/Ja/LC_MESSAGES/endless-sky.mo", ios::binary);
	REQUIRE(in.is_open());
	MoCatalog catalog;
	REQUIRE(catalog.Load(string(istreambuf_iterator<char>(in), istreambuf_iterator<char>())));
	const vector<pair<string, string>> samples = {
		{"data/human/intro missions.txt", "I've got a spot"},
		{"data/human/intro missions.txt", "<first> <last>,"},
		{"data/human/intro missions.txt", "I'm looking forward to traveling with you, Captain"},
		{"data/human/intro missions.txt", "As you're helping him wheel"},
		{"data/human/intro missions.txt", "Also make sure to visit"},
		{"data/_ui/help.txt", "The player info panel can be brought"},
		{"data/_ui/help.txt", "Welcome to the sky!"},
		{"data/_ui/help.txt", "When you reach a new system"},
		{"data/_ui/help.txt", "This is the trading panel."}
	};
	const regex token("<[^<>\\n]+>");
	const auto Tokens = [&](const string &text)
	{
		multiset<string> result;
		for(sregex_iterator it(text.begin(), text.end(), token), end; it != end; ++it)
			result.insert(it->str());
		return result;
	};
	for(const auto &[path, phrase] : samples)
	{
		INFO(path << ": " << phrase);
		ifstream source(root / path);
		string paragraph;
		for(string line; getline(source, line); )
			if(line.find(phrase) != string::npos && line.find('`') != string::npos)
			{
				const size_t begin = line.find('`');
				paragraph = line.substr(begin + 1, line.rfind('`') - begin - 1);
				break;
			}
		REQUIRE_FALSE(paragraph.empty());
		const string translated = catalog.Translate(paragraph + '\n');
		CHECK(translated != paragraph + '\n');
		CHECK(translated.back() == '\n');
		CHECK(Tokens(translated) == Tokens(paragraph));
		CHECK_FALSE(regex_search(translated, regex("\\{[0-9]+\\}")));
	}
}

TEST_CASE("Bundled gettext catalogs translate the starting scenario", "[translations]")
{
	const auto root = filesystem::path(__FILE__).parent_path().parent_path().parent_path().parent_path();
	const string title = "Endless Sky";
	const string description = "You grew up on New Boston, an uninteresting world in the Dirt Belt. "
		"You've dreamed of owning a starship ever since your first visit to the spaceport. "
		"After years of working at a textile mill, you've saved enough credits to apply for a pilot's license "
		"from the Republic. Now you must take out a loan on your first ship...";
	for(const string code : {"Ja", "Zh"})
	{
		INFO("Catalog: " << code);
		ifstream in(root / "languages" / code / "LC_MESSAGES" / "endless-sky.mo", ios::binary);
		REQUIRE(in.is_open());
		MoCatalog catalog;
		REQUIRE(catalog.Load(string(istreambuf_iterator<char>(in), istreambuf_iterator<char>())));
		CHECK_FALSE(catalog.Find(title).empty());
		CHECK(catalog.Translate(title) == catalog.Find(title));
		CHECK(catalog.Translate(description + "\n") != description + "\n");
		CHECK(catalog.Translate(description + "\n").back() == '\n');
	}
}

TEST_CASE("Every source system has a Japanese context and display lookup", "[translations]")
{
	const auto root = filesystem::path(__FILE__).parent_path().parent_path().parent_path().parent_path();
	ifstream in(root / "languages/Ja/LC_MESSAGES/endless-sky.mo", ios::binary);
	REQUIRE(in.is_open());
	MoCatalog catalog;
	REQUIRE(catalog.Load(string(istreambuf_iterator<char>(in), istreambuf_iterator<char>())));
	set<string> systems;
	for(const auto &file : filesystem::recursive_directory_iterator(root / "data"))
		if(file.is_regular_file() && file.path().extension() == ".txt")
			for(const auto &node : DataFile(file.path()))
				if(node.Size() >= 2 && node.Token(0) == "system")
					systems.insert(node.Token(1));
	REQUIRE(systems.size() > 600);
	const regex designation("([A-Z][A-Za-z]?-|(Ae|Is) (Ce|Il) [A-Z]-)[0-9]+");
	for(const string &name : systems)
	{
		INFO("System: " << name);
		const string_view translated = catalog.Find("System-" + name, name);
		REQUIRE_FALSE(translated.empty());
		// Map labels and mission substitutions currently look up the bare name.
		CHECK(catalog.Translate(name) == translated);
		if(regex_match(name, designation))
			CHECK(translated == name);
		else
			CHECK(translated != name);
	}
}
